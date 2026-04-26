# Business Requirements — Chip Fabrication Bottleneck Model

## 1. Problem Statement
Global semiconductor supply is concentrated in a small number of countries, fabs, and process nodes. When a geopolitical or natural event disrupts one of these nodes, downstream lead-times can blow out by months and ripple through every industry that consumes chips (automotive, defense, telecom, consumer electronics). Government and corporate-resilience teams need a way to **rank bottleneck nodes**, **quantify lead-time impact** under a hypothetical scenario, and **suggest mitigations** (alternate sourcing, inventory buffers, tech-substitution).

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Supply-chain resilience lead | Identify single-points-of-failure in chip supply | Top-5 bottleneck list per quarter |
| Policy analyst | Inform CHIPS-Act-style investment priorities | Ranking aligns with published shortage history |
| Procurement | Forecast lead-time impact of a forthcoming event | Lead-time MAE < 3 weeks |
| C-suite | Plan inventory + contracts | Top-3 mitigations per scenario |

## 3. Business Objectives
1. Ship a **bottleneck index per (country, node)** with reproducible methodology.
2. **Lead-time MAE < 3 weeks** vs back-tested 2020-23 shortage data.
3. Cover **≥ 8 distinct event types** in the scenario builder.
4. Return **top-3 mitigation suggestions** per assessed scenario.

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| Bottleneck-rank Spearman | Rank correlation vs 2021 shortage list | ≥ 0.70 | 0.42 |
| Lead-time MAE | Weeks, back-test | < 3 | 6.1 |
| Scenario coverage | Distinct event types supported | ≥ 8 | 3 |
| Mitigation precision @ 3 | Top-3 mitigations rated useful by analyst | ≥ 0.60 | n/a |

## 5. Scope
**In scope:** wafer-fab capacity at the (fab × node) level, public/synthetic event records, lead-time impact at the (country × node) level.
**Out of scope:** packaging/test (OSAT) capacity, raw-materials supply chain, customer-side allocation logic.

## 6. Constraints & Assumptions
- **Data sources:** synthetic + published only. No proprietary capacity data is used.
- **Latency:** scenario assessment p95 < 500 ms.
- **Compute:** CPU-only. Monte-Carlo uses ≤ 2,000 runs per scenario.

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Synthetic capacity numbers diverge from reality | High | Medium | Calibrate to published WSTS / SIA totals; document in data card |
| Event-severity scoring is subjective | High | Medium | Document severity rubric; expose as a tunable input |
| Mitigations read as "definitive advice" | Medium | High | Clear "scenario aid, not advice" disclaimer in API + UI |

## 8. Timeline
- Week 1 — synthetic data + EDA
- Week 2 — bottleneck index + correlation analysis
- Week 3 — Monte-Carlo lead-time + mitigation registry
- Week 4 — API + UI + model card
