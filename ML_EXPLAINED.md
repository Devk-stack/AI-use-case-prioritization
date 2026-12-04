# The modelling part, in plain English

## Why simulate?
Every input (value, cost, adoption, delivery risk) is a guess. A single "best guess" hides how wrong we could be. **Monte Carlo simulation** draws each input from a plausible range 10,000 times and shows the *spread* of outcomes instead of one number.

## What we simulate (all assumptions are illustrative)
- Annual value: triangular distribution (low, most likely, high).
- Build cost: most likely +/- 30%.
- Adoption: how much of the potential value is realised (50-100%).
- Delivery success: lower for riskier use cases.
Net value over 3 years is discounted at 8%.

## Reading the output
- **Expected net value**: average across scenarios.
- **P10 / P90**: a pessimistic and an optimistic scenario.
- **Probability positive**: how often the use case pays back within 3 years.
- **Top-5 stability**: how often it stays in the top 5 when assumptions change; a robust choice is one that stays in.

## What drives the result? (sensitivity)
We use **Spearman rank correlation** between each input and the outcome, a simple, model-free way to see which assumptions matter most.

## Interview Q&A
**Why not just score with a weighted matrix?** Matrices hide uncertainty; simulation shows risk.
**Where do the numbers come from?** They are illustrative placeholders; in a real engagement they come from client data and expert interviews. Say so up front.
**What would you do next?** Replace placeholders with client estimates and re-run; the pipeline is automated.
