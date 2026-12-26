# Bonus analyses

## 1. Do night users order more during the day too?

Cohort definition: among the 42,000 assigned customers, a **night user** has at least one delivered night order since launch; a **non-night user** has none. Day orders are counted across the same launch period. Zero day orders remain in the customer denominator.

| Cohort | Customers | Day orders | Day orders / customer | Day conversion | Day AOV |
|---|---:|---:|---:|---:|---:|
| Night users | 8,968 | 30,842 | 3.439 | 86.31% | ₹574.72 |
| No night order | 33,032 | 113,541 | 3.437 | 86.62% | ₹575.46 |

**Finding:** Night users do not appear to order materially more during the day. Average day-order frequency is nearly identical (3.439 vs 3.437), and day conversion/AOV are also very similar. This is descriptive, not causal: customers self-select into the night-user cohort.

## 2. Four-week night demand forecast

A simple ordinary-least-squares linear trend was fit to the eight observed weekly night-order totals. Forecasts are for the four weeks immediately after the dataset's last observed week (dataset ends 22 Nov 2026).

| Forecast week starting | Forecast night orders |
|---|---:|
| 23 Nov 2026 | 3,436 |
| 30 Nov 2026 | 3,384 |
| 7 Dec 2026 | 3,332 |
| 14 Dec 2026 | 3,281 |

**Caveat:** Only eight weekly observations are available, so this is a directional baseline, not a reliable production forecast. It does not model holidays, weather, marketing, seasonality, city differences or changes in operating policy. A stronger model needs more history and backtesting.
