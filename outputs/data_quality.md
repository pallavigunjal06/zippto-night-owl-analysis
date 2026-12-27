# Data quality

| issue | rows_affected | fix | rows_before | rows_after |
|---|---|---|---|---|
| UTC timestamps (legacy_pos) | 102224 | +5:30 to IST (done before anything else) | 340249 | 340249 |
| Non-canonical city spellings | 102359 | Trim, lowercase, map to 4 names | 340249 | 340249 |
| Duplicate order rows | 3702 | Keep one row per order_id | 340249 | 336547 |
| Test orders (is_test) | 900 | Removed | 336547 | 335647 |
| Refunds as negative rows | 10005 | Netted against original order | 335647 | 325642 |
| Cancelled orders | 8661 | Excluded from delivered | 325642 | 316981 |