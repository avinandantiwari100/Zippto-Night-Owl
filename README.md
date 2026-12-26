# Zippto Night Owl — Data Analyst (Gen AI) Round 2

**Project status:** Initial analysis generated from the supplied v1.1 dataset. Verify all assumptions and outputs before submission.

## Business question
Are Zippto's midnight–4 AM grocery orders creating profitable, sustainable growth?

## Quick start (Windows)
1. Install Python 3.10+.
2. Open this folder in VS Code.
3. Open Terminal and run:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python src/run_analysis.py
   streamlit run dashboard/app.py
   ```
4. The analysis script reads `data/raw/` and recreates files in `data/processed/` and `reports/`.

## Repository structure
- `data/raw/`: original supplied files; do not edit these.
- `data/processed/`: normalized, cleaned and analysis-ready post-launch dataset, margin tables and store-night coverage. The full 16-week delivered count is computed in the pipeline without storing a redundant second large CSV.
- `src/run_analysis.py`: reproducible cleaning, metrics, answer table and experiment analysis.
- `dashboard/app.py`: Streamlit dashboard.
- `reports/`: answer table, data-quality reconciliation, experiment readout and memo.
- `notebooks/`: walkthrough notebook.
- `visualizations/`: exported charts.

## Definitions
- Night: order placed from 00:00 through 03:59 IST.
- Since launch: order placed on/after 2026-09-28 00:00 IST.
- Analysis population: delivered, non-test orders, deduplicated by `order_id`.
- Refunds: negative rows with `-R` suffix; linked to base order and attached as refunded GMV.
- Timezone: `Z`-suffixed legacy POS timestamps are UTC; naive app timestamps are IST.
- Net GMV: GMV less linked refunded GMV.
- Net revenue for contribution: 22% × (GMV − discount − refunded GMV) + delivery fee.
- Contribution: net revenue − rider cost − ₹7 packaging − allocated night store cost.
- Night store cost: ₹2,300 per night-enabled store per night. For per-order contribution, the complete city store-night cost pool is allocated over that city's night orders. This includes every night-enabled store-night in the launch-to-end date range; in this dataset all 896 store-nights had at least one cleaned night order.

## Important caveats
1. AOV is calculated from gross GMV as requested; refund rate and net GMV separately account for refunds.
2. The experiment's AOV is descriptive among realized orders; conversion and orders per assigned user retain all assigned users in the denominator.
3. Bootstrap confidence intervals and permutation p-values are approximate, user-level resampling procedures.
4. Signup date differs slightly between groups (standardized mean difference about 0.026), while city mix and pre-launch order frequency are balanced. Treat randomization diagnostics transparently.
5. This dataset ends on 2026-11-22 for cleaned delivered orders. There are eight weekly launch-period cohorts.

## Main conclusion
Night orders are 16.89% of delivered orders since launch. Night contribution margin is approximately -₹24.36/order, compared with +₹94.88/order during day. Free delivery increases night orders per assigned user by about 14.85%, but does not significantly improve conversion or AOV and materially worsens contribution margin per assigned user. The weekly order-frequency lift fades to approximately zero in the final week.

## Reproducibility
Run `python src/run_analysis.py` to regenerate processed tables and reports. Run `python src/bonus_analysis.py` for the two optional bonus analyses. Do not edit raw source files.
