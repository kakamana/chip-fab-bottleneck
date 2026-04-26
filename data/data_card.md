# Data Card — #130 Chip Fab Bottleneck Model

## Dataset composition

| Layer | Source | Rows × cols | Purpose |
|-------|--------|-------------|---------|
| Fabs | Synthetic, calibrated to public WSTS / SIA totals | ≥ 5,000 × 5 | Capacity per (fab, node) |
| Events | Synthetic geopolitical event log | 5,000 × 5 | Disruption corpus for correlation |

Total ≥ 10,000 rows.

## Schema

`fabs.csv`
| Column | Type | Description |
|---|---|---|
| `fab_id` | str | Unique fab identifier (`F-00001` ...) |
| `country` | str | ISO-3 country code |
| `node_nm` | float | Process node in nm (3, 5, 7, 10, 14, 22, 28, 40, 65, 90, 130, 180) |
| `capacity_wpm` | int | Wafer-starts per month (300mm equivalent) |
| `owner` | str | Foundry / IDM owner (synthetic) |

`events.csv`
| Column | Type | Description |
|---|---|---|
| `event_id` | str | Unique event ID |
| `ts` | datetime | Event timestamp |
| `country` | str | Affected country |
| `event_type` | str | One of: earthquake, fire, export-control, sanctions, strike, power-cut, water-restriction, cyber |
| `severity` | int | 1 (minor) - 5 (catastrophic) |

## Known biases
- Marginal capacity totals are **calibrated** to public reports but exact per-fab numbers are synthetic.
- Event severity is a synthetic ordinal; real-world severity is a multi-dimensional construct.

## PII
None.

## Splits
- Time-rolling 12-month windows for the correlation model.
- Tagged `is_holdout=True` for the simulated 2020-23 shock period.

## Reproducing
```bash
python -m chip_fab.data
```
Deterministic with seed = 42.
