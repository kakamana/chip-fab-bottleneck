# Feasibility Study — Chip Fabrication Bottleneck Model

## 1. Data feasibility

| Aspect | Status | Note |
|--------|--------|------|
| Capacity data | Synthetic, calibrated to public sources | WSTS, SIA, Knometa public reports inform marginal totals |
| Event data | Synthetic event log (≥ 5,000 records) | Event types: earthquake, fire, export-control, sanctions, strike, power-cut, water-restriction, cyber |
| Geographic coverage | 12 countries × multiple nodes (3-180 nm) | Reflects real-world concentration: TW, KR, CN, JP, US dominate |
| Volume | ≥ 10,000 rows | 5,000+ fab-records + 5,000 events |

## 2. Technical feasibility

| Component | Technology | Risk |
|-----------|------------|------|
| Bottleneck index | scipy / pandas | Low |
| Geopolitical correlation | statsmodels OLS / sklearn | Low |
| Monte-Carlo simulator | numpy.random + custom propagation | Low |
| Alternate-supplier graph | networkx | Low |
| API | FastAPI | Low |
| UI | Next.js + Tailwind | Low |

## 3. Operational feasibility
- Single-developer maintainable.
- All dependencies are Dataiku-compatible (notebooks use only pandas/sklearn/scipy/statsmodels/networkx).

## 4. Ethical / governance
- No proprietary or classified inputs.
- Output is a **scenario-planning aid**; clearly disclaimed as not advice.
- No targeting or operational outputs.

## 5. Go/no-go: GO
Synthetic-data scope is sufficient to demonstrate the methodology. Real production deployment would require integration with a proprietary capacity feed (which is outside this portfolio scope).
