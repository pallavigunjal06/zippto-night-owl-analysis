"""Bonus: 4-week night demand forecast by city (linear trend x weekday factor), with a 2-week holdout."""
import numpy as np, pandas as pd
o = pd.read_parquet("outputs/orders.parquet")
d = o[o.is_night & o.since_launch].assign(day=lambda x: x.ist.dt.normalize()).groupby(["city", "day"]).size()

def fit(s, horizon, trend):
    t = np.arange(len(s))
    b, a = np.polyfit(t, s.values, 1) if trend else (0.0, s.values.mean())
    factor = (s / (a + b * t)).groupby(s.index.dayofweek).mean()
    idx = pd.date_range(s.index[-1] + pd.Timedelta(days=1), periods=horizon)
    tf = np.arange(len(s), len(s) + horizon)
    return pd.Series((a + b * tf) * factor.reindex(idx.dayofweek).values, idx)

out, errs = [], {True: [], False: []}
for city, s in d.groupby(level=0):
    s = s.droplevel(0)
    for trend in errs:
        errs[trend].append((fit(s[:-14], 14, trend) - s[-14:]).abs().sum() / s[-14:].sum())
    out.append((city, s))
mape = {k: float(np.mean(v)) for k, v in errs.items()}
use = mape[True] < mape[False]
f = pd.DataFrame({c: fit(s, 28, use) for c, s in out}).round().astype(int)
f.index.name = "date"
f.to_csv("outputs/forecast.csv")
weekly = f.groupby(np.arange(28) // 7 + 1).sum()
print("holdout WAPE with trend %.1f%%, flat %.1f%%; used %s" % (100*mape[True], 100*mape[False], "trend" if use else "flat"))
print(weekly)
