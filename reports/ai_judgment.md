# AI Judgment Log

## Where AI assisted
- Suggested a staged workflow, data-quality checks, Pandas transformations, metric definitions and experiment-readout structure.
- Helped draft reusable Python code, the answer table, dashboard scaffolding and CFO memo.
- Helped identify the correct unit of randomization for the free-delivery experiment: assigned customer.

## How outputs were checked
- Compared raw row counts and status totals with the source CSV.
- Confirmed duplicate `order_id` pairs agree on customer, store, rider, status, financial fields, delivery fields and normalized timestamp before retaining one record.
- Verified UTC rows against the `Z` suffix and `source_system`; app timestamps without `Z` were treated as IST.
- Reconciled all 10,005 deduplicated refund rows to a delivered base order.
- Recomputed the key metrics from the cleaned order-level table and compared totals with the answer table.
- Checked experiment denominators against the 42,000 unique assigned customers; zero-order users remain in conversion/frequency/margin-per-assigned-user denominators.
- Used user-level bootstrap resampling and permutation testing for experiment comparisons.

## One AI-assisted mistake / limitation encountered
An initial mixed-timezone parsing implementation attempted to place UTC-aware and IST-aware datetime values into one timezone-specific Series. It failed because the two sources had incompatible timezone representations. The failure was caught before any result was accepted. The implementation was replaced with a consistent UTC storage approach: parse `Z`-suffixed values as UTC, localize naive app timestamps as Asia/Kolkata, convert both to UTC for storage, then expose the normalized IST timestamp. No output from the failed attempt was used.

## Human judgment still required
- Confirm the Finance interpretation of refunds in contribution revenue and the supplied gross-margin assumptions.
- Confirm whether the evaluator expects a different exact definition for duplicate rows or experiment AOV.
- Review all findings and be prepared to explain the decisions; AI-generated code is not treated as evidence without data checks.
