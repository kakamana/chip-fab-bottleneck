"""Models — geopolitical correlation regressor + Monte-Carlo lead-time simulator."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline

from .features import build_feature_pipeline

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def train_correlation_model(events_features: pd.DataFrame, y: pd.Series, alpha: float = 1.0) -> Pipeline:
    """Ridge regression: event features → lead-time delta (weeks)."""
    pipe = Pipeline(steps=[
        ("preproc", build_feature_pipeline()),
        ("ridge", Ridge(alpha=alpha, random_state=0)),
    ])
    pipe.fit(events_features, y)
    return pipe


def evaluate_correlation_model(pipe: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
    pred = pipe.predict(X)
    return {"mae_weeks": float(mean_absolute_error(y, pred))}


@dataclass
class MonteCarloSpec:
    target_node_nm: float
    events: pd.DataFrame              # rows: event_type, country, severity
    mitigations_active: list[str]     # names from mitigations.csv
    n_runs: int = 2_000
    seed: int = 11


def monte_carlo_leadtime(
    spec: MonteCarloSpec,
    pipe: Pipeline,
    shares: pd.DataFrame,
    bottleneck_df: pd.DataFrame,
    mitigations: pd.DataFrame,
) -> dict:
    """Roll forward the chosen scenario and return distribution stats."""
    from .features import event_features

    rng = np.random.default_rng(spec.seed)
    base_events = spec.events.copy()
    base_events["ts"] = pd.Timestamp.utcnow()

    feats = event_features(base_events, shares)
    base_pred = pipe.predict(feats)

    bn = float(
        bottleneck_df.set_index("node_nm").loc[spec.target_node_nm, "bottleneck"]
    )
    mit_lookup = dict(zip(mitigations["mitigation"], mitigations["omega"]))
    mit_factor = max(0.0, 1.0 - sum(mit_lookup.get(m, 0.0) for m in spec.mitigations_active))

    samples = []
    for _ in range(spec.n_runs):
        sev_noise = rng.normal(0, 0.5, size=len(base_pred))
        sample = (base_pred + sev_noise).clip(min=0)
        samples.append(sample.sum() * (0.5 + bn) * mit_factor)
    arr = np.asarray(samples)
    return {
        "leadtime_p50_weeks": float(np.percentile(arr, 50)),
        "leadtime_p95_weeks": float(np.percentile(arr, 95)),
        "leadtime_mean_weeks": float(arr.mean()),
        "bottleneck_score": bn,
        "mitigation_factor": mit_factor,
    }


def save(obj, name: str) -> Path:
    path = MODEL_DIR / name
    joblib.dump(obj, path)
    return path


def load(name: str):
    return joblib.load(MODEL_DIR / name)
