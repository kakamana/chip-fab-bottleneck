"""Inference wrapper — assemble bottleneck + Monte-Carlo for a chosen scenario."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import models
from .features import bottleneck_score, country_node_share, hhi_per_node

PROCESSED = Path(__file__).resolve().parents[2] / "data" / "processed"


@lru_cache(maxsize=1)
def _load_artifacts():
    fabs = pd.read_csv(PROCESSED / "fabs.csv")
    mits = pd.read_csv(PROCESSED / "mitigations.csv")
    shares = country_node_share(fabs)
    hhi = hhi_per_node(shares)
    bn = bottleneck_score(shares, hhi)
    try:
        pipe = models.load("correlation_ridge.pkl")
    except FileNotFoundError:
        pipe = None
    return dict(fabs=fabs, shares=shares, hhi=hhi, bn=bn, mits=mits, pipe=pipe)


MITIGATION_RECOMMENDATIONS = {
    "earthquake":         ["inventory_buffer_90d", "reroute_alt_fab", "substitute_adj_node"],
    "fire":               ["reroute_alt_fab", "inventory_buffer_90d", "substitute_adj_node"],
    "export-control":     ["substitute_adj_node", "diplomatic_channel", "reshore_new_fab"],
    "sanctions":          ["diplomatic_channel", "substitute_adj_node", "inventory_buffer_90d"],
    "strike":             ["reroute_alt_fab", "inventory_buffer_90d", "substitute_adj_node"],
    "power-cut":          ["inventory_buffer_90d", "reroute_alt_fab", "substitute_adj_node"],
    "water-restriction":  ["substitute_adj_node", "reroute_alt_fab", "inventory_buffer_90d"],
    "cyber":              ["inventory_buffer_90d", "reroute_alt_fab", "substitute_adj_node"],
}


def assess(chip_node: float, scenario: dict) -> dict:
    """`scenario` is a dict like {events: [{event_type, country, severity}, ...]}."""
    art = _load_artifacts()
    events = pd.DataFrame(scenario.get("events", []))
    if events.empty:
        events = pd.DataFrame([
            {"event_type": "fire", "country": "TWN", "severity": 3}
        ])

    spec = models.MonteCarloSpec(
        target_node_nm=chip_node,
        events=events,
        mitigations_active=scenario.get("mitigations_active", []),
    )

    if art["pipe"] is None:
        # Untrained: synthesize a plausible delta using the bottleneck score directly
        bn = float(art["bn"].set_index("node_nm").loc[chip_node, "bottleneck"])
        leadtime = events["severity"].sum() * (1 + bn) * 1.4
        bottleneck_score_value = bn
    else:
        result = models.monte_carlo_leadtime(
            spec, art["pipe"], art["shares"], art["bn"], art["mits"]
        )
        leadtime = result["leadtime_mean_weeks"]
        bottleneck_score_value = result["bottleneck_score"]

    # Top mitigation suggestions: union of per-event recommendations, deduped, top 3
    suggestions: list[str] = []
    for et in events["event_type"]:
        for m in MITIGATION_RECOMMENDATIONS.get(et, []):
            if m not in suggestions:
                suggestions.append(m)
    suggestions = suggestions[:3]

    return dict(
        bottleneck_score=float(bottleneck_score_value),
        leadtime_days=float(leadtime * 7.0),
        mitigations=suggestions,
    )
