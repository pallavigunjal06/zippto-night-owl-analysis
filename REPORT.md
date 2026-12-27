# CFO memo: Night delivery (00:00-04:00)

**Decision: do not keep nights as they are.** End free delivery now. Close night operations in Gurugram and Hyderabad. Keep Bengaluru and Mumbai for an 8-week trial with a ₹25 fee and a stop rule.

**Evidence** (28 Sep to 22 Nov, delivered orders)

1. **Nights lose money.** Contribution is **-₹21.52 per night order** against +₹97.17 in the day, about **₹6.3 lakh lost in 8 weeks** (₹10.1 lakh if refunds are deducted in full). Rider cost is ₹58 and store cost about ₹70 per night order.
2. **The loss is concentrated.** Margin per night order: Hyderabad -₹52, Gurugram -₹51, Mumbai -₹9, Bengaluru -₹2.
3. **Free delivery does not pay, and its effect faded.** Night orders per user rose 14.9%, but night margin per user fell ₹12.48 (95% CI -14.16 to -10.80) before store cost. The weekly lift fell from 37% in week 9 to 0% in week 16. There is no significant lift in conversion or day orders, so we see no evidence of a wider habit.

**Expected result of the plan.** If Bengaluru and Mumbai behave like the control group, they make about **+₹0.7 lakh per 8 weeks** before refunds, but **-₹1.7 lakh** after deducting refunds in full. This is break-even at best, not a profit engine.

**Stop rule.** After 8 weeks, close a city whose night contribution after refunds is still negative. At current unit margins that needs about 12% more orders than the control rate in Bengaluru and 29% more in Mumbai.

**Risks**

- Only 8 weeks of night data, one season. The fee scenario assumes everyone behaves like the control group.
- Closing two cities may lose customers who would have ordered in the day too. The data cannot measure this.
- Costs are cost-sheet assumptions: a flat ₹2,300 per store-night and fixed rider rates.
- Night refund rate is 2.72% against 1.81% in the day.
- Growth's habit case: 85.7% of night customers ordered at night at least twice. That shows repeat use, not extra day orders.


---

## Data quality

| issue | rows_affected | fix | rows_before | rows_after |
|---|---|---|---|---|
| UTC timestamps (legacy_pos) | 102224 | +5:30 to IST (done before anything else) | 340249 | 340249 |
| Non-canonical city spellings | 102359 | Trim, lowercase, map to 4 names | 340249 | 340249 |
| Duplicate order rows | 3702 | Keep one row per order_id | 340249 | 336547 |
| Test orders (is_test) | 900 | Removed | 336547 | 335647 |
| Refunds as negative rows | 10005 | Netted against original order | 335647 | 325642 |
| Cancelled orders | 8661 | Excluded from delivered | 325642 | 316981 |

## Unit economics

Store cost is spread over each store-week's night orders. The headline margin follows the cost sheet, which does not mention refunds; the last column also deducts refunded value in full.

### By hour band

| hour_band | orders | aov | net_revenue | rider | packaging | store | cm | cm_after_full_refunds |
|---|---|---|---|---|---|---|---|---|
| 00-04 night | 29343 | 475.08 | 113.71 | 58.0 | 7.0 | 70.23 | -21.52 | -34.44 |
| 04-08 | 4329 | 577.28 | 139.44 | 34.0 | 7.0 | 0.0 | 98.44 | 88.95 |
| 08-12 | 26216 | 572.89 | 138.48 | 34.0 | 7.0 | 0.0 | 97.48 | 86.5 |
| 12-17 | 39435 | 579.37 | 139.88 | 34.0 | 7.0 | 0.0 | 98.88 | 88.43 |
| 17-22 | 59747 | 573.48 | 138.58 | 34.0 | 7.0 | 0.0 | 97.58 | 87.42 |
| 22-24 | 14656 | 575.48 | 139.02 | 42.0 | 7.0 | 0.0 | 90.02 | 79.39 |

### By city

| city | period | orders | aov | net_revenue | rider | packaging | store | cm | cm_after_full_refunds |
|---|---|---|---|---|---|---|---|---|---|
| Bengaluru | day | 48679 | 574.42 | 138.8 | 34.81 | 7.0 | 0.0 | 96.98 | 86.48 |
| Bengaluru | night | 10070 | 477.32 | 114.39 | 58.0 | 7.0 | 51.16 | -1.77 | -15.06 |
| Gurugram | day | 25770 | 577.5 | 139.44 | 34.81 | 7.0 | 0.0 | 97.63 | 87.27 |
| Gurugram | night | 5239 | 471.39 | 112.68 | 58.0 | 7.0 | 98.34 | -50.65 | -63.53 |
| Hyderabad | day | 25581 | 575.15 | 138.94 | 34.8 | 7.0 | 0.0 | 97.14 | 87.01 |
| Hyderabad | night | 5061 | 478.21 | 114.65 | 58.0 | 7.0 | 101.8 | -52.14 | -63.64 |
| Mumbai | day | 44353 | 575.08 | 138.96 | 34.82 | 7.0 | 0.0 | 97.14 | 86.62 |
| Mumbai | night | 8973 | 472.94 | 113.01 | 58.0 | 7.0 | 57.42 | -9.41 | -22.73 |

## Scenario: fee charged to everyone

| city | orders_8wk | margin_before_store | refund_per_order | store_cost | profit_8wk | profit_after_refunds_8wk | cm_per_order | actual_profit_8wk |
|---|---|---|---|---|---|---|---|---|
| Bengaluru | 9552 | 61.83 | 13.7 | 5.152e+05 | 7.543e+04 | -5.543e+04 | 7.9 | -1.782e+04 |
| Gurugram | 4727 | 61.08 | 13.73 | 5.152e+05 | -2.265e+05 | -2.914e+05 | -47.92 | -2.654e+05 |
| Hyderabad | 4809 | 63.28 | 9.9 | 5.152e+05 | -2.109e+05 | -2.585e+05 | -43.85 | -2.639e+05 |
| Mumbai | 8220 | 61.93 | 13.52 | 5.152e+05 | -6086 | -1.172e+05 | -0.74 | -8.442e+04 |

## Answer table: the 12 questions

### Q1 Delivered orders after cleaning (16 weeks)

| delivered_orders |
|---|
| 316981 |

```sql
SELECT count(*) AS delivered_orders FROM orders;
```

### Q2 Net GMV (GMV minus refunds) by city since launch, ranked

| rnk | city | net_gmv |
|---|---|---|
| 1 | Bengaluru | 32123771.74 |
| 2 | Mumbai | 29164027.49 |
| 3 | Gurugram | 17017372.66 |
| 4 | Hyderabad | 16815852.52 |

```sql
SELECT rank() OVER (ORDER BY sum(gmv-refund) DESC) AS rnk, city, round(sum(gmv-refund),2) AS net_gmv
FROM orders WHERE since_launch GROUP BY city ORDER BY rnk;
```

### Q3 Night share of orders since launch (%)

| night_share_pct |
|---|
| 16.89 |

```sql
SELECT round(100*avg(is_night::INT),2) AS night_share_pct FROM orders WHERE since_launch;
```

### Q4 AOV (GMV), night vs day, since launch

| period | aov |
|---|---|
| night | 475.08 |
| day | 575.3 |

```sql
SELECT if(is_night,'night','day') AS period, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

### Q5 On-time %, night vs day, since launch

| period | on_time_pct |
|---|---|
| night | 80.31 |
| day | 66.58 |

```sql
SELECT if(is_night,'night','day') AS period, round(100*avg(on_time::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

### Q6 Contribution margin per order, night vs day, since launch

| period | cm_per_order |
|---|---|
| night | -21.52 |
| day | 97.17 |

```sql
WITH x AS (SELECT is_night, count(*) n, sum(net_revenue-rider_cost-packaging) c FROM orders WHERE since_launch GROUP BY 1)
SELECT if(is_night,'night','day') AS period,
  round((c - if(is_night,(SELECT sum(cost) FROM store_nights),0))/n,2) AS cm_per_order
FROM x ORDER BY 1 DESC;
```

### Q7 Night contribution margin per night order by city (most negative first)

| city | night_cm_per_order |
|---|---|
| Hyderabad | -52.14 |
| Gurugram | -50.65 |
| Mumbai | -9.41 |
| Bengaluru | -1.77 |

```sql
WITH o AS (SELECT city, count(*) n, sum(net_revenue-rider_cost-packaging) c FROM orders WHERE since_launch AND is_night GROUP BY 1),
     s AS (SELECT city, sum(cost) store_cost FROM store_nights GROUP BY 1)
SELECT city, round((c-store_cost)/n,2) AS night_cm_per_order FROM o JOIN s USING(city) ORDER BY 2;
```

### Q8 Night repeat rate (%)

| night_repeat_pct |
|---|
| 85.72 |

```sql
WITH c AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1)
SELECT round(100*avg((n>=2)::INT),2) AS night_repeat_pct FROM c;
```

### Q9 Refund rate (refunded GMV / GMV, %), by the ORIGINAL order's time

| period | refund_rate_pct |
|---|---|
| night | 2.719 |
| day | 1.81 |

```sql
SELECT if(is_night,'night','day') AS period, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct
FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

### Q10 Duplicate order rows removed

| duplicate_rows |
|---|
| 3702 |

```sql
SELECT (SELECT count(*) FROM std) - (SELECT count(*) FROM dedup) AS duplicate_rows;
```

### Q11 Raw rows stamped in UTC

| utc_rows |
|---|
| 102224 |

```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```

### Q12 Night orders per ASSIGNED user since launch (users with zero orders included)

| free_delivery | control | lift_pct |
|---|---|---|
| 0.7467 | 0.6501 | 14.85 |

```sql
WITH a AS (SELECT customer_id, experiment_group g FROM read_csv('data/experiment_assignment.csv')),
     n AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1),
     r AS (SELECT g, sum(coalesce(n,0))/count(*) AS per_user FROM a LEFT JOIN n USING(customer_id) GROUP BY g)
SELECT round(f.per_user,4) AS free_delivery, round(c.per_user,4) AS control,
       round(100*(f.per_user/c.per_user-1),2) AS lift_pct
FROM (SELECT * FROM r WHERE g='free_delivery') f, (SELECT * FROM r WHERE g='control') c;
```

## Experiment readout

Users: free 21098, control 20902. Sample ratio mismatch p = 0.339. City mix p = 0.492.

### Pre-launch balance
| metric | free | control | diff | ci_low | ci_high | lift_pct | p |
|---|---|---|---|---|---|---|---|
| pre_orders | 3.408 | 3.414 | -0.006549 | -0.06483 | 0.05173 | -0.1918 | 0.8257 |
| pre_gmv | 1962 | 1973 | -11.13 | -46.19 | 23.93 | -0.5642 | 0.5337 |
| signup | 7.396e+05 | 7.396e+05 | 2.952 | 0.7419 | 5.161 | 0.0003991 | 0.008844 |

### Effects since launch (per assigned user)
| metric | free | control | diff | ci_low | ci_high | lift_pct | p |
|---|---|---|---|---|---|---|---|
| converted | 0.2153 | 0.2118 | 0.003531 | -0.004307 | 0.01137 | 1.668 | 0.3773 |
| night_orders | 0.7467 | 0.6501 | 0.09658 | 0.06696 | 0.1262 | 14.85 | 1.644e-10 |
| day_orders | 3.454 | 3.421 | 0.03263 | -0.02598 | 0.09124 | 0.9537 | 0.2752 |
| night_cm | 27.82 | 40.3 | -12.48 | -14.16 | -10.8 | -30.96 | 4.114e-48 |
| total_cm | 364.4 | 371.8 | -7.465 | -13.77 | -1.158 | -2.008 | 0.02035 |
| total_cm_after_refunds | 318.9 | 327.7 | -8.773 | -15.02 | -2.529 | -2.677 | 0.00589 |

Night AOV: free 475.54 vs control 474.54; diff 0.99, 95% CI [-4.07, 6.07]

### Novelty check
| week | free | control | lift_pct | lift_low | lift_high |
|---|---|---|---|---|---|
| 9 | 0.1084 | 0.07937 | 36.57 | 28.02 | 45.13 |
| 10 | 0.1003 | 0.07889 | 27.19 | 18.9 | 35.48 |
| 11 | 0.09536 | 0.08511 | 12.05 | 4.291 | 19.8 |
| 12 | 0.09044 | 0.07904 | 14.42 | 6.471 | 22.38 |
| 13 | 0.0883 | 0.08014 | 10.19 | 2.313 | 18.07 |
| 14 | 0.09167 | 0.08148 | 12.51 | 4.678 | 20.34 |
| 15 | 0.08797 | 0.08186 | 7.467 | -0.3733 | 15.31 |
| 16 | 0.08423 | 0.08425 | -0.02886 | -7.498 | 7.44 |

Weeks 9-12 ("early") vs 13-16 ("late"):
| metric | free | control | diff | ci_low | ci_high | lift_pct | p |
|---|---|---|---|---|---|---|---|
| early | 0.3945 | 0.3224 | 0.07213 | 0.05491 | 0.08935 | 22.37 | 2.188e-16 |
| late | 0.3522 | 0.3277 | 0.02445 | 0.008 | 0.04089 | 7.459 | 0.003575 |

![novelty](outputs/novelty.png)

## Experiment: could it be wrong?

- Group sizes and city mix are balanced, and so are pre-launch orders and GMV. Signup date differs by about 3 days (p = 0.009): small, but not zero.
- Several metrics were tested without multiple-comparison correction. The main effect (night orders, p < 0.000001) survives any correction; the total margin effect (p = 0.02) is weaker.
- The novelty pattern rests on weekly estimates with wide intervals. Week 16 alone does not prove the effect is permanently zero.
- Users in the same store share riders, so free delivery could affect the control group's delivery times (spillover).

## Bonus

- **Day ordering:** free delivery changed day orders per user by +1.0% (95% CI includes zero). This uses the randomised groups, so it is not confounded like comparing night users with everyone else.
- **4-week night forecast:** linear trend with weekday factors, in `outputs/forecast.csv`. Error on a 2-week holdout (WAPE) was 8.1%. It does not model the fee change or store closures.

## AI usage

- **Where AI helped:** Claude (Anthropic) wrote the cleaning SQL, the analysis scripts, the dashboard and a draft of this report.
- **Checks in the work:** UTC copies were confirmed to match their IST duplicates after +5:30; refunds were confirmed to sit 6 hours after their order, so they are dated by the original order; store-nights were checked for gaps (none had zero orders).
- **Where AI was wrong:** the first city mapping missed the spelling `BLR`, so question 2 showed five cities. It was caught in that output and fixed by taking the city from the store table and adding `blr` to the mapping.

