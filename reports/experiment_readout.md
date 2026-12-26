# Experiment readout — Free delivery vs control

## Design and denominator
- Randomization unit: customer (`customer_id`).
- Assigned users: free delivery **21,098**; control **20,902** (42,000 total).
- Outcome window: delivered night orders since 28 September 2026, 00:00 IST.
- All assigned users remain in the denominator, including users with zero night orders.
- Treatment is the assigned group, not observed delivery-fee value.

## Main results

| Metric | Free delivery | Control | Difference (treatment − control) | 95% CI for difference | p-value |
|---|---:|---:|---:|---:|---:|
| Night conversion | 21.53% | 21.18% | +0.35 pp | −0.41 to +1.12 pp | 0.372 |
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 | +0.0662 to +0.1266 | <0.001 |
| AOV (GMV / order) | ₹475.54 | ₹474.54 | +₹0.99 | −₹4.25 to +₹6.02 | 0.711 |
| Contribution / assigned user | −₹26.69 | −₹7.26 | −₹19.43 | −₹20.85 to −₹18.02 | <0.001 |

Night-order frequency relative lift = **+14.85%** (user-level bootstrap 95% CI approximately **+9.88% to +20.06%**).

Contribution margin per night order: treatment **−₹35.74**; control **−₹11.17**.

## Randomization checks
- City mix: chi-square p = **0.492** (no evidence of city allocation imbalance).
- Pre-launch delivered-order frequency: means **3.408** treatment vs **3.414** control; Welch test p = **0.826**.
- Signup date: standardized mean difference = **0.026**; treatment mean signup date is about **2.95 days later**. The very small difference is statistically detectable at this sample size, so it is disclosed rather than ignored.

## Novelty effect
Weekly relative lift in night orders per assigned user:

| week_start   |   relative_lift_pct |
|:-------------|--------------------:|
| 2026-09-28   |           36.5735   |
| 2026-10-05   |           27.1882   |
| 2026-10-12   |           12.0466   |
| 2026-10-19   |           14.4234   |
| 2026-10-26   |           10.1906   |
| 2026-11-02   |           12.5093   |
| 2026-11-09   |            7.46685  |
| 2026-11-16   |           -0.028864 |

The lift falls from **36.57%** in the first launch week to approximately **0%** in the final week. This pattern is consistent with a novelty effect; it does not prove the cause. The final week is one weekly observation and should not be over-interpreted.

## Interpretation
Free delivery is associated with a statistically significant increase in night-order frequency, but not with a significant increase in conversion or AOV. Contribution per assigned user is significantly worse in the free-delivery group. The frequency lift also fades over time. The evidence does not support scaling blanket free delivery under the current cost structure.

## Methods and uncertainty
- Conversion, frequency and contribution comparisons use customer-level data and retain zero-order assigned users.
- Confidence intervals use customer-level bootstrap resampling.
- p-values for conversion, frequency and contribution use two-sided customer-level permutation tests.
- AOV is the ratio of total GMV to total orders; its CI and p-value use customer-level resampling/permutation of user-level GMV and order totals.
- Results are conditional on the supplied assignment table and observed data; statistical significance does not remove possible unmeasured confounding or implementation issues.
