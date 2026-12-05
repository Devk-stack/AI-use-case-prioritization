# AI use-case portfolio: where should a health system invest first?

> **[Open the live dashboard](https://devk-stack.github.io/AI-use-case-prioritization/dashboard.html)** · [Excel models](excel/) · [Charts](charts/)

![Key chart](charts/01_ranking.png)

> **Simulated data:** all figures in this project are generated for demonstration and clearly do not describe a real organization.

## The answer
**Fund five use cases first: they carry about $60M of expected 3-year net value for $11.8M of build cost.** The top ranked is Ambient clinical documentation ($14.5M expected, 75% chance of payback).

## Charts

![01 ranking](charts/01_ranking.png)

![02 value vs ease](charts/02_value_vs_ease.png)

![03 payback odds](charts/03_payback_odds.png)

_Interactive dashboard: download `dashboard.html` and open it in any browser (GitHub shows HTML files as code, not as a page)._

## What we found
1. **Top five by expected value:** Ambient clinical documentation, Prior-authorisation automation, Coding and CDI assist, Staffing and shift optimisation, Claim denial prediction.
2. **Safest bet:** Appointment no-show prediction pays back in 95% of scenarios.
3. **High potential but high risk:** Sepsis early warning ranks #6 with a 56% payback chance; the downside is large if delivery fails.
4. **What moves the answer most:** delivery success (rank correlation 0.70), then value.

## What we recommend
- Fund the top five first and stage-gate the rest.
- Pilot high-risk clinical use cases only with a clinical champion and a validation plan.

> **[Open the live dashboard](https://devk-stack.github.io/AI-use-case-prioritization/dashboard.html)** · [Excel models](excel/) · [Charts](charts/)

![Key chart](charts/01_ranking.png)
- Replace the illustrative assumptions with client estimates before committing budget.

> **Data note:** Every input is an illustrative planning assumption, not client or industry data. The value is the method; replace the inputs to use it.

## How we got there
1. Define 12 candidate use cases with low / likely / high value, build cost, run cost, timeline and delivery risk.
2. Simulate 10,000 scenarios per use case (value, cost, adoption, delivery success), discounting at 8%.
3. Summarise expected value, P10/P90, payback odds and top-5 stability with SQL (DuckDB).
4. Run a rank-correlation sensitivity to see which assumptions matter (see `ML_EXPLAINED.md`).

**Data:** Illustrative planning assumptions for a hypothetical 6-hospital health system (not client data); 10,000 simulated scenarios

## What is in this folder
| File | Purpose |
|---|---|
| `analysis.py` | Pipeline |
| `queries.sql` | SQL summaries |
| `ML_EXPLAINED.md` | Plain-English guide + interview Q&A |
| `dashboard.html` | Interactive dashboard |
| `charts/` | Three charts |
| `excel/` | Formula dashboard + native PivotTables |
| `data/` | Assumptions and outputs |

## Reproduce
```bash
pip install pandas numpy scipy matplotlib plotly xlsxwriter duckdb
python analysis.py
```
