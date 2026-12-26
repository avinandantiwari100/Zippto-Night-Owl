# CFO Decision Memo — Zippto Night Owl
**Date:** 25 December 2026  
**Scope:** Delivered, non-test, deduplicated orders; launch period from 28 September through 22 November 2026.

## Decision
**Do not scale the midnight–4 AM service in its current operating and pricing model.** Keep it as a tightly controlled, redesigned pilot only where management can improve per-order economics. Prioritize immediate review of Hyderabad and Gurugram; test revised pricing, rider deployment and store footprint in Bengaluru and Mumbai before expanding.

## Three pieces of evidence
1. **Night unit economics are negative.** Night contribution is approximately **−₹24.36 per delivered order**, versus **+₹94.88** for day orders. All four cities are negative at night: Hyderabad **−₹54.67**, Gurugram **−₹53.49**, Mumbai **−₹12.34**, Bengaluru **−₹4.69** per night order.
2. **Demand exists, but does not prove profitability.** Night orders represent **16.89%** of post-launch delivered orders; **85.72%** of customers with a night order placed at least two. Night AOV is **₹475.08**, below day AOV **₹575.30**. Night on-time performance is **80.31%**, above day at **66.58%**.
3. **Free delivery raises frequency but worsens economics.** Treatment produced **0.7467** night orders per assigned user versus **0.6501** in control (**+14.85%**, 95% bootstrap CI for relative lift approximately **+9.88% to +20.06%**). Conversion and AOV differences are not statistically significant. Contribution margin per assigned user is **−₹26.69** in treatment versus **−₹7.26** in control, a **₹19.43 deterioration** (95% CI **−₹20.85 to −₹18.02**).

## Risks and caveats
- The frequency lift is not persistent: weekly relative lift declines from **36.6%** in the first launch week to approximately **0%** in the final week, consistent with a novelty effect.
- The experiment is broadly balanced on city mix and pre-launch order frequency, but signup-date balance shows a small difference. Statistical results are observationally estimated from the supplied assignment and transaction data; unmeasured imbalance remains possible.
- Contribution results depend on the supplied 22% gross margin assumption, rider cost schedule, ₹7 packaging cost and ₹2,300 per night-enabled store-night. Validate these assumptions with Finance and Operations.
- Night refund rate is **2.72%**, versus **1.81%** during day. Investigate the drivers before scaling.
- This is a historical launch-period readout, not a guarantee of future demand or profitability.

## Recommended next actions
1. Pause blanket free delivery for night orders; test a fee or minimum basket threshold with a pre-registered experiment.
2. Review Hyderabad and Gurugram night operations first; preserve Bengaluru/Mumbai only as monitored pilots while redesigning fixed-cost allocation and staffing.
3. Set city/hour-level contribution and service-level guardrails; expand only after sustained positive contribution with adequate statistical power.
