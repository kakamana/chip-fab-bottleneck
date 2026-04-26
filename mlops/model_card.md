# Model Card — Chip Fabrication Bottleneck Model

## Intended use
Scenario-planning aid for supply-chain resilience analysts. Returns a bottleneck score per chip node, an expected lead-time impact for a chosen scenario, and a small set of mitigation suggestions.

## Out of intended use
- Procurement contracting decisions.
- Investment / trading decisions.
- Any operational decision without analyst-in-the-loop review.

## Training data
Fully synthetic, calibrated to public WSTS / SIA / CSET / Brookings totals. See `data/data_card.md` and `data/data_sources.md`.

## Model family
- Bottleneck index — closed-form (HHI + max-share + 1/k).
- Geopolitical-correlation regressor — Ridge over event features.
- Monte-Carlo lead-time simulator — N=2,000 default.

## Metrics (target, held-out)
| Metric | Target |
|--------|--------|
| Bottleneck-rank Spearman | ≥ 0.70 |
| Lead-time MAE (weeks) | < 3 |
| Scenario coverage | ≥ 8 event types |

## Limitations
- Synthetic per-fab capacity numbers; only marginal totals are calibrated.
- Severity is a synthetic ordinal; real events are multi-dimensional.
- Mitigation weights are static defaults — would be refined per-organization in production.

## Ethical considerations
- Disclaimer is returned on every API response.
- No proprietary or classified inputs.
- Output is decision-support, not decision-making.
