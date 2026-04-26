# Methodology — Chip Fabrication Bottleneck Model

Three layers:
1. **Concentration / bottleneck index** per (country, node).
2. **Geopolitical-correlation model** linking events to lead-time deltas.
3. **Monte-Carlo lead-time simulator** rolling those forward under a chosen scenario.

> Production model uses a custom systems-analysis stack (graph min-cuts + ABM).
> The notebook demo uses a **scipy + sklearn fallback** so it runs in Dataiku DSS without
> custom packages.

---

## 1. Concentration / bottleneck index

For each (country $c$, node $n$):

$$ \text{share}_{c,n} = \frac{\sum_{f \in F_{c,n}} \text{cap}_f}{\sum_{f \in F_n} \text{cap}_f} $$

The Herfindahl-Hirschman Index per node:

$$ \text{HHI}_n = \sum_c \text{share}_{c,n}^2 \in [0, 1] $$

Bottleneck score per node:

$$ B_n = \alpha \cdot \text{HHI}_n + \beta \cdot \max_c \text{share}_{c,n} + \gamma \cdot (1 / k_n) $$

where $k_n$ is the number of countries with non-zero share at node $n$, and $\alpha=\beta=\gamma=\tfrac{1}{3}$ in the default config. Higher $B_n$ → more brittle.

## 2. Geopolitical-correlation model

For each event $e$ with type $t$, country $c$, and severity $s_e \in [1,5]$:

$$ \Delta\text{leadtime}_{c,n,e} = \theta_t \cdot s_e \cdot \text{share}_{c,n} \cdot \text{HHI}_n $$

Coefficients $\theta_t$ are fit by **OLS** (statsmodels) over historical (event, lead-time-delta) pairs in the synthetic corpus, regularized with ridge in the sklearn fallback.

## 3. Monte-Carlo lead-time simulator

For a scenario consisting of a set of events $E$ and a target node $n^*$:

```
for k in 1..N:
    sample severity perturbations: s_e ← s_e + Normal(0, 0.5)
    sample mitigations active:    m_i ← Bernoulli(p_i)
    compute Δleadtime = Σ_{e∈E} θ_t s_e share_{c,n*} HHI_{n*} · (1 - Σ_i m_i ω_i)
    record
return distribution mean, p95
```

Default $N = 2,000$. Mitigation weights $\omega_i$ live in `data/processed/mitigations.csv`.

## 4. Alternate-supplier graph (extension)

A networkx graph $G = (V, E)$ where:
- $V$ = fabs + nodes
- Edges connect fabs to the nodes they can produce
- A node $n$'s **min-cut** capacity gives a hard upper bound on resilient supply

The bottleneck score is augmented with $1 / \text{min-cut}(n)$ when graph data is available.

## 5. Mitigation registry

| Mitigation | Lead-time recovery | Capex required |
|---|---|---|
| Reroute to alternate fab (same node) | 30-50% | low |
| Substitute to adjacent node (e.g. 5→7nm) | 20-40% | medium |
| Inventory buffer (90 days) | 60-80% (short shock) | medium |
| Re-shore new fab (3-5 yr) | 0% short, 100% long | very high |
| Diplomatic / export-control de-escalation | 30-100% | political |

## 6. Cross-validation

- Time-series split on the synthetic event log (rolling 12-month window).
- Hold out the simulated 2020-23 shock period as the back-test set.

## 7. References

- Khan, *AI Chips: What They Are and Why They Matter*, CSET, 2020.
- Mathieson et al., *Chip-Making in a Geopolitical World*, Brookings, 2023.
- WSTS / SIA, *State of the Industry* annual reports.
- Newman, *Networks: An Introduction*, OUP, 2010 (HHI + min-cut treatment).
