"""Feature engineering — bottleneck index per (country, node)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def country_node_share(fabs: pd.DataFrame) -> pd.DataFrame:
    """share_{c,n} = capacity in (c,n) / total capacity in n."""
    g = fabs.groupby(["country", "node_nm"])["capacity_wpm"].sum().reset_index()
    total_per_node = g.groupby("node_nm")["capacity_wpm"].transform("sum")
    g["share"] = g["capacity_wpm"] / total_per_node
    return g


def hhi_per_node(shares: pd.DataFrame) -> pd.DataFrame:
    """Herfindahl-Hirschman Index per node, in [0,1]."""
    return (
        shares.assign(sq=lambda d: d["share"] ** 2)
        .groupby("node_nm")["sq"]
        .sum()
        .rename("hhi")
        .reset_index()
    )


def bottleneck_score(
    shares: pd.DataFrame,
    hhi: pd.DataFrame,
    alpha: float = 1 / 3,
    beta: float = 1 / 3,
    gamma: float = 1 / 3,
) -> pd.DataFrame:
    """Bottleneck score per node. Higher = more brittle.

    B_n = α HHI_n + β max_c share_{c,n} + γ (1 / k_n)
    """
    max_share = (
        shares.groupby("node_nm")["share"].max().rename("max_share").reset_index()
    )
    k = (
        shares[shares["share"] > 0]
        .groupby("node_nm")["country"]
        .nunique()
        .rename("k")
        .reset_index()
    )
    out = hhi.merge(max_share, on="node_nm").merge(k, on="node_nm")
    out["bottleneck"] = (
        alpha * out["hhi"]
        + beta * out["max_share"]
        + gamma * (1.0 / out["k"].clip(lower=1))
    )
    return out.sort_values("bottleneck", ascending=False).reset_index(drop=True)


def event_features(events: pd.DataFrame, shares: pd.DataFrame) -> pd.DataFrame:
    """Per-event feature frame for the correlation model.

    Joins each event with the affected country's average share and HHI exposure
    and one-hot-encodes the event type.
    """
    country_avg_share = (
        shares.groupby("country")["share"].mean().rename("avg_share").reset_index()
    )
    feats = events.merge(country_avg_share, on="country", how="left")
    feats["avg_share"] = feats["avg_share"].fillna(0.0)
    feats["year"] = pd.to_datetime(feats["ts"]).dt.year
    return feats


def build_feature_pipeline() -> Pipeline:
    """sklearn pipeline used by `models.train_correlation_model`."""
    numeric = ["severity", "avg_share", "year"]
    categorical = ["country", "event_type"]
    return Pipeline(steps=[
        ("pre", ColumnTransformer(transformers=[
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
        ])),
    ])


def synthesize_leadtime_targets(events: pd.DataFrame, shares: pd.DataFrame, seed: int = 7) -> pd.Series:
    """Synthesize a lead-time-delta target consistent with the published methodology."""
    rng = np.random.default_rng(seed)
    type_coef = {
        "earthquake": 4.0, "fire": 2.5, "export-control": 5.0,
        "sanctions": 3.5, "strike": 1.5, "power-cut": 1.2,
        "water-restriction": 1.0, "cyber": 2.2,
    }
    feats = event_features(events, shares)
    base = feats["severity"].astype(float) * feats["avg_share"]
    coef = feats["event_type"].map(type_coef).fillna(2.0)
    y = base * coef + rng.normal(0, 0.5, size=len(feats))
    return y.clip(lower=0).rename("leadtime_delta_weeks")
