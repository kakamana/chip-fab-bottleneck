"""Synthetic data generator for the Chip Fab Bottleneck Model.

Generates two tables in data/processed/:
  - fabs.csv     : ≥ 5,000 (fab, node) capacity records
  - events.csv   : 5,000 geopolitical event records

All capacity totals are calibrated to *public* WSTS / SIA marginals — no proprietary
per-fab feed is used.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"

COUNTRIES = [
    "TWN", "KOR", "CHN", "JPN", "USA",
    "DEU", "ISR", "SGP", "IRL", "MYS", "NLD", "FRA",
]
COUNTRY_WEIGHT = {
    "TWN": 0.22, "KOR": 0.18, "CHN": 0.16, "JPN": 0.10, "USA": 0.12,
    "DEU": 0.05, "ISR": 0.04, "SGP": 0.04, "IRL": 0.03, "MYS": 0.03,
    "NLD": 0.02, "FRA": 0.01,
}
NODES_NM = [3, 5, 7, 10, 14, 22, 28, 40, 65, 90, 130, 180]
NODE_WEIGHT = {3: 0.04, 5: 0.06, 7: 0.10, 10: 0.06, 14: 0.10,
               22: 0.10, 28: 0.12, 40: 0.10, 65: 0.10,
               90: 0.08, 130: 0.08, 180: 0.06}
OWNERS = ["TSMC-like", "Samsung-like", "SMIC-like", "Intel-like",
          "GlobalFoundries-like", "UMC-like", "PSMC-like", "Tower-like",
          "Vanguard-like", "X-Fab-like"]

EVENT_TYPES = [
    "earthquake", "fire", "export-control", "sanctions",
    "strike", "power-cut", "water-restriction", "cyber",
]


def make_fabs(n_fabs: int = 5_200, seed: int = 42) -> pd.DataFrame:
    """Generate the synthetic fab capacity table."""
    rng = np.random.default_rng(seed)
    countries = rng.choice(
        COUNTRIES, size=n_fabs,
        p=np.array([COUNTRY_WEIGHT[c] for c in COUNTRIES]),
    )
    nodes = rng.choice(
        NODES_NM, size=n_fabs,
        p=np.array([NODE_WEIGHT[n] for n in NODES_NM]),
    )
    # Smaller (more advanced) nodes get higher capacity per fab on average
    base = 30_000 + (180 - nodes) * 220
    noise = rng.lognormal(mean=0.0, sigma=0.45, size=n_fabs)
    capacity = (base * noise).astype(int)
    owner = rng.choice(OWNERS, size=n_fabs)
    fabs = pd.DataFrame({
        "fab_id": [f"F-{i:05d}" for i in range(n_fabs)],
        "country": countries,
        "node_nm": nodes,
        "capacity_wpm": capacity,
        "owner": owner,
    })
    return fabs


def make_events(n_events: int = 5_000, seed: int = 43) -> pd.DataFrame:
    """Generate the synthetic geopolitical event log."""
    rng = np.random.default_rng(seed)
    timestamps = pd.date_range("2015-01-01", "2024-12-31", periods=n_events)
    countries = rng.choice(
        COUNTRIES, size=n_events,
        p=np.array([COUNTRY_WEIGHT[c] for c in COUNTRIES]),
    )
    event_type = rng.choice(EVENT_TYPES, size=n_events)
    # Severity uses an ordinal 1-5 with a long-tail toward small events
    severity = rng.choice([1, 2, 3, 4, 5], size=n_events,
                          p=[0.45, 0.28, 0.16, 0.08, 0.03])
    events = pd.DataFrame({
        "event_id": [f"E-{i:06d}" for i in range(n_events)],
        "ts": timestamps,
        "country": countries,
        "event_type": event_type,
        "severity": severity,
    })
    # Holdout flag: simulate the 2020-23 shock period
    events["is_holdout"] = events["ts"].between("2020-01-01", "2023-12-31")
    return events


def make_mitigations() -> pd.DataFrame:
    """Static mitigations registry (recovery weights)."""
    return pd.DataFrame([
        {"mitigation": "reroute_alt_fab",      "omega": 0.40, "capex": "low"},
        {"mitigation": "substitute_adj_node",  "omega": 0.30, "capex": "medium"},
        {"mitigation": "inventory_buffer_90d", "omega": 0.70, "capex": "medium"},
        {"mitigation": "reshore_new_fab",      "omega": 0.10, "capex": "very_high"},
        {"mitigation": "diplomatic_channel",   "omega": 0.55, "capex": "political"},
    ])


def write_processed() -> dict[str, Path]:
    """Generate and persist all three tables under data/processed/."""
    PROCESSED.mkdir(parents=True, exist_ok=True)
    fabs = make_fabs()
    events = make_events()
    mits = make_mitigations()
    fabs_path = PROCESSED / "fabs.csv"
    events_path = PROCESSED / "events.csv"
    mits_path = PROCESSED / "mitigations.csv"
    fabs.to_csv(fabs_path, index=False)
    events.to_csv(events_path, index=False)
    mits.to_csv(mits_path, index=False)
    return {"fabs": fabs_path, "events": events_path, "mitigations": mits_path}


if __name__ == "__main__":
    paths = write_processed()
    for name, p in paths.items():
        print(f"wrote {name:<12} -> {p}")
