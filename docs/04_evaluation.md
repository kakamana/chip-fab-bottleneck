# Evaluation Plan — Chip Fabrication Bottleneck Model

## 1. Held-out evaluation
- Split: rolling 12-month time window on the synthetic event log.
- Holdout: simulated 2020-23 shock period (events tagged `is_holdout=True`).

## 2. Headline metrics

| Metric | Target | Calculation |
|--------|--------|-------------|
| Bottleneck-rank Spearman | ≥ 0.70 | `scipy.stats.spearmanr(model_rank, ground_truth_rank)` |
| Lead-time MAE (weeks) | < 3 | `mean_absolute_error(y_true, y_pred)` |
| Scenario coverage | ≥ 8 event types | count distinct event types supported |
| Mitigation precision @ 3 | ≥ 0.60 | analyst-rated top-3 hit rate |

## 3. Calibration
- Compare Monte-Carlo p50 / p95 lead-time intervals against back-test actuals.
- Acceptable miscoverage: ≤ 5 percentage points beyond nominal.

## 4. Sensitivity
- Vary $\alpha$, $\beta$, $\gamma$ in the bottleneck score within ±20%.
- Report the set of nodes that change rank by ≥ 3 positions.

## 5. Failure modes
- Single-fab nodes not in dataset → flag as "out of scope" rather than guessing.
- Cyber events without a clear-target country → conservative assumption: severity divided across all countries with non-zero share.
