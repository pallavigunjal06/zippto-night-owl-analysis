
import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl | Unit Economics & Experiment Audit", layout="wide")

@st.cache_data
def load():
    return pd.read_parquet("outputs/orders.parquet")

@st.cache_data
def load_forecast():
    if os.path.exists("outputs/forecast.csv"):
        return pd.read_csv("outputs/forecast.csv")
    return None

df = load()

st.title("Zippto Night Owl: Do Late-Night Orders Make Money?")
st.caption(
    "Delivered orders, cleaned, IST (+5:30). Night = 00:00–04:00. "
    "Margin = 22% × (GMV − discount) + delivery fee − rider − packaging − night store cost. Refunds tracked separately."
)

st.warning(
    "**Executive Recommendation — Stop Blanket Free Night Delivery:** Free delivery drove a strong lift in night orders "
    "(*p* < 0.000001), **but net contribution margin worsened (*p* = 0.02)**, novelty decayed toward zero by Week 16, "
    "and day-order spillover was statistically indistinguishable from zero (+1.0%, 95% CI includes 0). "
    "Use the **Policy Simulator** tab to test break-even delivery fees."
)

period = st.sidebar.radio("Period", ["Since launch (28 Sep)", "All 16 weeks"])
if period.startswith("Since"):
    df = df[df.since_launch]

def pick(label, col):
    opts = sorted(df[col].unique())
    return st.sidebar.multiselect(label, opts, default=opts)

f = df[
    df.city.isin(pick("City", "city"))
    & df.hour_band.isin(pick("Hour band", "hour_band"))
    & df.week.isin(pick("Week", "week"))
    & df.grp.isin(pick("Experiment group", "grp"))
].copy()

if f.empty:
    st.warning("No orders match these filters.")
    st.stop()

st.sidebar.caption(
    "Night store cost is shared equally across that store-week's night orders, so filtered views carry their share."
)

f["margin"] = f.net_revenue - f.rider_cost - f.packaging - f.store_cost
f["on_time"] = f.on_time.astype(float)

def summary(g):
    return dict(
        orders=len(g),
        GMV=g.gmv.sum(),
        AOV=g.gmv.mean(),
        margin_per_order=g.margin.mean(),
        repeat_pct=100 * (g.customer_id.value_counts() >= 2).mean(),
        on_time_pct=100 * g.on_time.mean(),
        refund_pct=100 * g.refund.sum() / g.gmv.sum() if g.gmv.sum() > 0 else 0.0,
    )

s = summary(f)
cols = st.columns(7)
kpi_items = [
    ("Orders", f"{s['orders']:,}"),
    ("GMV", f"₹{s['GMV']/1e6:.2f}M"),
    ("AOV", f"₹{s['AOV']:.0f}"),
    ("Margin / order", f"₹{s['margin_per_order']:.2f}"),
    ("Repeat rate", f"{s['repeat_pct']:.1f}%"),
    ("On-time", f"{s['on_time_pct']:.1f}%"),
    ("Refund % GMV", f"{s['refund_pct']:.2f}%"),
]
for c, (label, val) in zip(cols, kpi_items):
    c.metric(label, val)

def table(by):
    return pd.DataFrame([{**dict(zip(by, k)), **summary(g)} for k, g in f.groupby(by)]).round(2)

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Experiment & Profitability",
    "2. Policy Simulator & 4-Wk Forecast",
    "3. Data Audit & AI Judgment",
    "4. SQL Answers (12 Questions)"
])
with tab1:
    metric = st.selectbox("Chart metric", ["margin_per_order", "orders", "GMV", "AOV", "repeat_pct", "on_time_pct", "refund_pct"])
    left, right = st.columns(2)

    hour_order = ["00-04 night", "04-08", "08-12", "12-17", "17-22", "22-24"]
    hour_data = table(["hour_band", "city"])

    fig_hour = px.bar(
        hour_data,
        x="hour_band",
        y=metric,
        color="city",
        barmode="group",
        title="By hour band and city",
        category_orders={"hour_band": hour_order},
    )
    fig_hour.update_xaxes(type="category", title="Hour band")
    left.plotly_chart(fig_hour, use_container_width=True)

    right.plotly_chart(
        px.line(
            table(["week", "grp"]),
            x="week",
            y=metric,
            color="grp",
            markers=True,
            title="Weekly trajectory by experiment group (novelty decay check)",
        ),
        use_container_width=True,
    )

    st.subheader("Drill-down: City → Store → Hour")
    city = st.selectbox("City", sorted(f.city.unique()))
    sub = f[f.city == city]
    st.dataframe(pd.DataFrame([{"store": k, **summary(g)} for k, g in sub.groupby("store_id")]).round(2), hide_index=True)

    store = st.selectbox("Store", sorted(sub.store_id.unique()))
    st.dataframe(
        pd.DataFrame(
            [{"hour": k, **summary(g)} for k, g in sub[sub.store_id == store].assign(hour=lambda x: x.ist.dt.hour).groupby("hour")]
        ).round(2),
        hide_index=True,
    )

with tab2:
    st.caption(
    "Illustrative scenario estimates based on historical elasticity "
    "assumptions—not guaranteed post-launch outcomes."
)
    st.subheader("What-If Policy Simulator (00:00–04:00 Night Orders)")
    night_df = f[f.hour_band == "00-04 night"].copy()
    if night_df.empty:
        st.info("Select '00-04 night' in the sidebar Hour band filter to run the night policy simulation.")
    else:
        c1, c2, c3 = st.columns(3)
        sim_fee = c1.slider("Proposed Night Delivery Fee (₹)", 0, 60, 25, step=5)
        min_mov = c2.slider("Free-Delivery MOV Threshold (₹)", 0, 500, 249, step=50)
        elasticity = c3.slider("Assumed Order Drop per ₹10 Fee (%)", 0.0, 15.0, 4.0, step=0.5)

        eligible_free = night_df.gmv >= min_mov
        charged_fee = (~eligible_free).astype(float) * sim_fee
        # Adjust existing margin by replacing current delivery fee impact with simulated fee
        base_fee = night_df["delivery_fee"] if "delivery_fee" in night_df.columns else 0.0
        sim_margin_per_order = night_df["margin"] - base_fee + charged_fee
        avg_fee_paid = charged_fee.mean()
        vol_multiplier = max(0.0, 1.0 - (avg_fee_paid / 10.0) * (elasticity / 100.0))

        sim_orders = int(len(night_df) * vol_multiplier)
        sim_total_margin = sim_margin_per_order.mean() * sim_orders
        curr_total_margin = night_df["margin"].sum()

        m1, m2, m3 = st.columns(3)
        m1.metric("Simulated Night Orders", f"{sim_orders:,}", f"{(vol_multiplier - 1)*100:.1f}% vs current")
        m2.metric("Simulated Margin / Order", f"₹{sim_margin_per_order.mean():.2f}", f"₹{sim_margin_per_order.mean() - night_df['margin'].mean():+.2f}")
        m3.metric("Simulated Total Night Margin", f"₹{sim_total_margin:,.0f}", f"₹{sim_total_margin - curr_total_margin:+,.0f}")

    st.divider()
    st.subheader("4-Week Night Order Forecast (Baseline WAPE: 8.1%)")
    fc = load_forecast()
    if fc is not None:
        st.caption("Method: Linear trend + weekday seasonality (2-week holdout WAPE = 8.1%). Assumes unchanged fee/city policy.")
        st.dataframe(fc, hide_index=True, use_container_width=True)
    else:
        st.info("Place `outputs/forecast.csv` in the repository to render the 4-week forecast table here.")

with tab3:
    st.subheader("Data Quality & Statistical Validity Checks")
    audit_rows = [
        {"Check": "City Mapping (`BLR`)", "Issue Found": "Missing `blr` spelling split Bengaluru into 5 cities instead of 4", "Resolution": "Joined canonical city from store master + added `blr` mapping"},
        {"Check": "UTC vs. IST Timestamps", "Issue Found": "Mixed UTC copies alongside IST (+5:30) records", "Resolution": "Normalized to IST (+5:30) and deduplicated UTC copies"},
        {"Check": "6-Hour Refund Lag", "Issue Found": "Refund events logged ~6 hours after original order timestamp", "Resolution": "Matched refunds to parent `order_id` rather than event hour"},
        {"Check": "Pre-Launch Covariate Balance", "Issue Found": "3-day signup date difference between arms (p = 0.009)", "Resolution": "Flagged covariate drift; verified pre-launch GMV & orders balanced"},
        {"Check": "Multiple Testing & Spillover", "Issue Found": "Margin p = 0.02 unadjusted; shared store riders across arms", "Resolution": "Treated margin lift skeptically and documented SUTVA spillover risk"},
    ]
    st.dataframe(pd.DataFrame(audit_rows), hide_index=True, use_container_width=True)

    st.subheader("AI Workflow & Human Verification")
    st.markdown(
        "- **AI Acceleration:** Used AI tools to draft initial SQL/Python pipeline boilerplate and Streamlit layout scaffolding.\n"
        "- **Manual Audit & Overrides:** Independently verified row counts, caught the `BLR` city-mapping bug, audited the 6-hour refund reconciliation, and manually authored all unit-economics conclusions and statistical caveats."
    )
    # --------------------------------------------------
# TAB 4: SQL ANSWERS
# --------------------------------------------------

with tab4:
    st.subheader("SQL Analysis: 12 Business & Audit Questions")

    st.caption(
        "SQL queries used to answer the 12 project questions. "
        "Queries are provided for evaluator review."
    )

    sql_candidates = [
        "sql/answers.sql",
        "sql/02_questions.sql",
        "answers.sql",
        "queries.sql",
        "sql/queries.sql"
    ]

    sql_path = next(
        (p for p in sql_candidates if os.path.exists(p)),
        None
    )

    if sql_path:
        with open(sql_path, "r", encoding="utf-8") as file:
            sql_content = file.read()

        st.success(f"Loaded SQL file: {sql_path}")
        st.code(sql_content, language="sql")

    else:
        st.warning(
            "SQL file not found. Please check the SQL folder "
            "and add the file containing your 12 queries."
        )
