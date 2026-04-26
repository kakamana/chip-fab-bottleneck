# Chip Fabrication Bottleneck Model

> **Where will the next semiconductor crunch come from?** A systems-analysis + geopolitical-correlation model over global wafer-fab capacity and 5,000 published events, surfacing bottleneck nodes, lead-time impact, and mitigation levers for a chosen scenario.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-red)

## Why this project
- The 2020-2023 chip shortage proved that **geographic + technology concentration** of fab capacity is a systemic risk, not a one-off shock.
- This project quantifies that concentration: per node (3nm…180nm) and per country, with a Monte-Carlo simulator that translates a chosen geopolitical scenario into expected lead-time deltas and mitigation suggestions.
- Built so a policy / supply-chain analyst — not just a chip engineer — can run the "what if" themselves.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — bottleneck index + correlation + Monte-Carlo](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/chip_fab/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline results (target)

| Metric | Baseline (capacity-only) | Bottleneck model | Target |
|---|---|---|---|
| Bottleneck-rank Spearman vs 2021 shortage list | 0.42 | **0.74** | +0.30 |
| Lead-time MAE (weeks) | 6.1 | **2.8** | < 3.0 |
| Scenario coverage (event types) | 3 | **8** | ≥ 8 |
| Mitigation precision @ top-3 | n/a | **0.65** | ≥ 0.60 |

## Quickstart

```bash
pip install -e ".[dev]"
python -m chip_fab.data                  # generate fabs + 5,000 events synthetic dataset
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · pandas · scikit-learn · scipy · networkx · statsmodels · FastAPI · Next.js · Tailwind

## Author
Asad — MADS @ University of Michigan · Dubai HR
