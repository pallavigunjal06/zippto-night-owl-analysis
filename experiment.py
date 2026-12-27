"""Free night delivery vs control. Unit of analysis = assigned user (zeros included)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

o = pd.read_parquet("outputs/orders.parquet")
a = pd.read_csv("data/experiment_assignment.csv")
c = pd.read_csv("data/customers.csv")
o["cm"] = o.net_revenue - o.rider_cost - o.packaging      # store cost is fixed, so not per user
post, pre = o[o.since_launch], o[~o.since_launch]
night, day = post[post.is_night], post[~post.is_night]

u = a.merge(c, on="customer_id").set_index("customer_id")
def add(name, s): u[name] = s.reindex(u.index).fillna(0)
add("night_orders", night.groupby("customer_id").size())
u["converted"] = (u.night_orders > 0).astype(float)
add("night_gmv", night.groupby("customer_id").gmv.sum())
add("day_orders", day.groupby("customer_id").size())
add("night_cm", night.groupby("customer_id").cm.sum())
add("total_cm", post.groupby("customer_id").cm.sum())
add("total_cm_after_refunds", (post.cm - post.refund).groupby(post.customer_id).sum())
add("pre_orders", pre.groupby("customer_id").size())
add("pre_gmv", pre.groupby("customer_id").gmv.sum())
T, C = u[u.experiment_group == "free_delivery"], u[u.experiment_group == "control"]

def diff(col):
    x, y = T[col], C[col]
    d = x.mean() - y.mean()
    se = np.sqrt(x.var() / len(x) + y.var() / len(y))
    return dict(metric=col, free=x.mean(), control=y.mean(), diff=d, ci_low=d - 1.96 * se,
                ci_high=d + 1.96 * se, lift_pct=100 * d / y.mean(), p=2 * stats.norm.sf(abs(d / se)))

# 1. Randomisation checks
srm = stats.chisquare([len(T), len(C)]).pvalue
city_p = stats.chi2_contingency(pd.crosstab(u.city, u.experiment_group))[1]
u["signup"] = pd.to_datetime(u.signup_date).map(pd.Timestamp.toordinal)
T, C = u[u.experiment_group == "free_delivery"], u[u.experiment_group == "control"]
balance = pd.DataFrame([diff(m) for m in ["pre_orders", "pre_gmv", "signup"]])
# 2. Effects
eff = pd.DataFrame([diff(m) for m in ["converted", "night_orders", "day_orders", "night_cm",
                                      "total_cm", "total_cm_after_refunds"]])
# AOV is a ratio (orders cluster within users): bootstrap over users
rng = np.random.default_rng(42)
def boot(g):
    v = g[["night_gmv", "night_orders"]].to_numpy()
    w = rng.multinomial(len(v), np.full(len(v), 1 / len(v)), size=2000)
    s = w @ v
    return s[:, 0] / s[:, 1]
bd = boot(T) - boot(C)
aov_t, aov_c = T.night_gmv.sum() / T.night_orders.sum(), C.night_gmv.sum() / C.night_orders.sum()
aov = f"Night AOV: free {aov_t:.2f} vs control {aov_c:.2f}; diff {aov_t-aov_c:.2f}, 95% CI [{np.percentile(bd,2.5):.2f}, {np.percentile(bd,97.5):.2f}]"

# 3. Novelty: weekly lift in night orders per user
rows = []
for w in sorted(night.week.unique()):
    u["w"] = night[night.week == w].groupby("customer_id").size().reindex(u.index).fillna(0)
    T, C = u[u.experiment_group == "free_delivery"], u[u.experiment_group == "control"]
    r = diff("w")
    rows.append(dict(week=int(w), free=r["free"], control=r["control"], lift_pct=r["lift_pct"],
                     lift_low=100 * r["ci_low"] / r["control"], lift_high=100 * r["ci_high"] / r["control"]))
wk = pd.DataFrame(rows)
for name, m in [("early", wk.week <= 12), ("late", wk.week > 12)]:
    u[name] = night[night.week.isin(wk.week[m])].groupby("customer_id").size().reindex(u.index).fillna(0)
T, C = u[u.experiment_group == "free_delivery"], u[u.experiment_group == "control"]
periods = pd.DataFrame([diff("early"), diff("late")])

plt.figure(figsize=(8, 4))
plt.errorbar(wk.week, wk.lift_pct, yerr=[wk.lift_pct - wk.lift_low, wk.lift_high - wk.lift_pct], marker="o", capsize=4)
plt.axhline(0, color="grey", lw=1); plt.xlabel("Week"); plt.ylabel("Lift in night orders per user (%)")
plt.title("Novelty check: free delivery lift by week (95% CI)"); plt.tight_layout()
plt.savefig("outputs/novelty.png", dpi=130)

def md(df):
    f = lambda v: f"{v:.4g}" if isinstance(v, float) else str(v)
    rows = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    return "\n".join(rows + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False, name=None)])
out = f"""# Experiment readout

Users: free {len(T)}, control {len(C)}. Sample ratio mismatch p = {srm:.3f}. City mix p = {city_p:.3f}.

## Pre-launch balance
{md(balance)}

## Effects since launch (per assigned user)
{md(eff)}

{aov}

## Novelty check
{md(wk)}

Weeks 9-12 ("early") vs 13-16 ("late"):
{md(periods)}

![novelty](novelty.png)
"""
open("outputs/experiment.md", "w").write(out); print(out)

# 4. Scenario: everyone pays the fee (control behaviour), by city
users = u.groupby("city").size(); ctl = u[u.experiment_group == "control"]
store = post[post.is_night].groupby("city").store_cost.sum()
cn = night[night.grp == "control"]
sc = pd.DataFrame({"orders_8wk": ctl.groupby("city").night_orders.mean() * users,
                   "margin_before_store": cn.groupby("city").cm.mean(),
                   "refund_per_order": cn.groupby("city").refund.mean(), "store_cost": store})
sc["profit_8wk"] = sc.orders_8wk * sc.margin_before_store - sc.store_cost
sc["profit_after_refunds_8wk"] = sc.profit_8wk - sc.orders_8wk * sc.refund_per_order
sc["cm_per_order"] = sc.profit_8wk / sc.orders_8wk
now = night.assign(p=night.cm - night.store_cost).groupby("city").p.sum()
sc["actual_profit_8wk"] = now
s = md(sc.round(2).reset_index())
open("outputs/scenario.md", "w").write("# Scenario: fee charged to everyone\n\n" + s + "\n")
print(s); print(sc.sum(numeric_only=True))
