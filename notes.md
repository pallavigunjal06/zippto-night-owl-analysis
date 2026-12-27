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
