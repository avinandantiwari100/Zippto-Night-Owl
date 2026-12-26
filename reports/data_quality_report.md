# M1 — Data quality report

## Population and reconciliation
- Raw `orders.csv`: **340,249 rows**.
- After deduplicating on `order_id`: **336,547 rows**.
- Clean delivered, non-test orders across all 16 weeks: **316,981**.
- Post-launch delivered, non-test orders: **173,726**.

## Planted issues and fixes

| Issue | Raw rows affected | After deduplication / handling | Fix |
|---|---:|---:|---|
| Duplicate order rows | 3,702 extra rows | 0 duplicate `order_id` values | Deduplicate on `order_id`; retain app copy after checking business fields and normalized timestamp agree. |
| City spelling variants | 102,359 raw rows (101,205 after deduplication) | 0 noncanonical city labels | Map `Bangalore`, `BLR` → Bengaluru; `Bombay` → Mumbai; `Gurgaon` → Gurugram; `Hyd` → Hyderabad; normalize case/whitespace. |
| UTC timestamps | 102,224 raw rows | 0 unnormalized UTC timestamps | `Z`-suffixed legacy POS rows parsed as UTC; naive app timestamps treated as IST. Convert both to a common timezone, then derive IST hour/date. |
| Refund rows | 10,128 raw rows | 10,005 unique refund rows | Deduplicate refund `order_id`, strip `-R`, link negative GMV to base delivered order. Keep as financial adjustment; do not count as delivered order. |
| Test orders | 917 raw rows | 900 after dedup; 0 included | Exclude `is_test=True`. Of the 900 deduplicated test rows, 870 were delivered and 30 cancelled. |
| Cancelled orders | 8,793 raw rows | 8,691 after dedup; 0 included | Exclude because analysis population is delivered orders only. |

## Delivered-order reconciliation
- Raw delivered rows: **321,328**.
- Deduplicated delivered rows: **317,851**.
- Delivered test rows removed: **870**.
- Final clean delivered orders: **316,981**.

## Duplicate decision validation
There are **3,702 extra rows** from repeated `order_id` values. Each duplicate pair was checked: customer, store, rider, status, GMV, discount, delivery fee, promised/delivered minutes, test flag, normalized city and normalized timestamp agree. The app record is retained as the canonical copy. This avoids double-counting one transaction represented in both app and legacy POS systems.

There are also **1,133 byte-for-byte duplicate rows** within the raw file; these are included in the 3,702 duplicate rows removed by the `order_id` rule, not counted again.

## Timezone decision
- All **102,224** UTC-stamped rows are from `legacy_pos` and carry a trailing `Z`.
- App rows are naive local timestamps and are treated as IST.
- A naive timestamp is not automatically UTC. Applying `utc=True` to every row would shift app timestamps incorrectly and could misclassify orders around midnight.
- Night classification is performed only after normalization to IST: hours 0, 1, 2 and 3.

## Refund treatment
All **10,005** deduplicated refund rows link to a delivered base order. The refund amount is the absolute value of the negative refund-row GMV and is attached to the original order. Refund rows remain in the financial reconciliation but are not treated as separate delivered orders.

## Final checks
- Final delivered `order_id` is unique.
- Final city labels are exactly Bengaluru, Mumbai, Gurugram and Hyderabad.
- No test or cancelled orders are in the delivered analysis table.
- All linked refund rows have a valid delivered base order.
