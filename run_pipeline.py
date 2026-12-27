"""Clean the raw data, answer the 12 questions, write tables used by the report and dashboard."""
import re, duckdb, pandas as pd

con = duckdb.connect()
con.execute(open("sql/01_clean.sql").read())
q = lambda s: con.execute(s).df()
n = lambda s: con.execute(s).fetchone()[0]

# Data quality log
raw, std_n, dd, cl = (n(f"SELECT count(*) FROM {t}") for t in ["raw", "raw", "dedup", "clean"])
dq = pd.DataFrame([
    ("UTC timestamps (legacy_pos)", n("SELECT count(*) FROM raw WHERE created_at LIKE '%Z'"), "+5:30 to IST (done before anything else)", raw, raw),
    ("Non-canonical city spellings", n("SELECT count(*) FROM raw WHERE city NOT IN ('Mumbai','Bengaluru','Gurugram','Hyderabad')"), "Trim, lowercase, map to 4 names", raw, raw),
    ("Duplicate order rows", raw - dd, "Keep one row per order_id", raw, dd),
    ("Test orders (is_test)", dd - cl, "Removed", dd, cl),
    ("Refunds as negative rows", n("SELECT count(*) FROM clean WHERE status='REFUNDED'"), "Netted against original order", cl, cl - n("SELECT count(*) FROM clean WHERE status='REFUNDED'")),
    ("Cancelled orders", n("SELECT count(*) FROM clean WHERE status='CANCELLED'"), "Excluded from delivered", cl - n("SELECT count(*) FROM clean WHERE status='REFUNDED'"), n("SELECT count(*) FROM orders")),
], columns=["issue", "rows_affected", "fix", "rows_before", "rows_after"])

def md(df):
    rows = [list(map(str, df.columns))] + [[str(v) for v in r] for r in df.itertuples(index=False, name=None)]
    out = ["| " + " | ".join(r).replace("\n", " ") + " |" for r in rows]
    out.insert(1, "|" + "---|" * len(df.columns))
    return "\n".join(out)

answers = ["# Answer table: the 12 questions"]
for block in re.split(r"\n(?=-- Q)", open("sql/02_questions.sql").read()):
    title, sql = block.strip().split("\n", 1)
    res = q(sql)
    print(title, "\n", res.to_string(index=False))
    answers.append(f"## {title[3:]}\n\n{md(res)}\n\n```sql\n{sql.strip()}\n```")
open("outputs/answers.md", "w").write("\n\n".join(answers))
open("outputs/data_quality.md", "w").write("# Data quality\n\n" + md(dq))
print(dq.to_string(index=False))

# Unit economics by band and city (store cost allocated to night orders of the same store-week)
con.execute("""
CREATE TABLE sw AS SELECT store_id, CAST(date_diff('day',DATE '2026-08-03',night)//7+1 AS INT) AS week, sum(cost) c
  FROM store_nights GROUP BY 1,2;
CREATE TABLE fact AS
WITH k AS (SELECT store_id, week, count(*) n FROM orders WHERE is_night AND since_launch GROUP BY 1,2)
SELECT o.*, CASE WHEN o.is_night AND o.since_launch THEN coalesce(sw.c/k.n,0) ELSE 0 END AS store_cost,
  CASE WHEN hr<4 THEN '00-04 night' WHEN hr<8 THEN '04-08' WHEN hr<12 THEN '08-12'
       WHEN hr<17 THEN '12-17' WHEN hr<22 THEN '17-22' ELSE '22-24' END AS hour_band
FROM orders o LEFT JOIN k USING(store_id,week) LEFT JOIN sw USING(store_id,week);
""")
print("unallocated store-weeks:", n("SELECT count(*) FROM sw ANTI JOIN (SELECT DISTINCT store_id,week FROM fact WHERE is_night) USING(store_id,week)"))
M = """count(*) orders, round(avg(gmv),2) aov, round(avg(net_revenue),2) net_revenue,
 round(avg(rider_cost),2) rider, 7.0 packaging, round(avg(store_cost),2) store,
 round(avg(net_revenue-rider_cost-packaging-store_cost),2) cm,
 round(avg(net_revenue-rider_cost-packaging-store_cost-refund),2) cm_after_full_refunds"""
for name, g in [("band", "hour_band"), ("city", "city, if(is_night,'night','day') AS period")]:
    keys = "hour_band" if name == "band" else "city, period"
    t = q(f"SELECT {g}, {M} FROM fact WHERE since_launch GROUP BY {keys} ORDER BY {keys}")
    open(f"outputs/economics_by_{name}.md", "w").write(md(t)); print(t.to_string(index=False))
t = q(f"SELECT if(is_night,'night','day') period, grp, {M} FROM fact WHERE since_launch GROUP BY 1,2 ORDER BY 1,2"); print(t.to_string(index=False))
print(q("SELECT store_id, round(sum(net_revenue-rider_cost-packaging)/8/7,0) per_night_contrib, count(*)/56.0 orders_per_night FROM fact WHERE is_night GROUP BY 1 ORDER BY 2 DESC LIMIT 4"))
print(q("SELECT grp,is_night,delivery_fee,sum((discount>0)::INT) disc,count(*) n FROM fact WHERE since_launch GROUP BY ALL ORDER BY ALL"))

con.execute("""COPY (SELECT order_id,customer_id,store_id,city,ist,week,hour_band,is_night,since_launch,
  coalesce(grp,'unassigned') grp,gmv,refund,net_revenue,rider_cost,packaging,store_cost,on_time FROM fact)
  TO 'outputs/orders.parquet' (FORMAT parquet, COMPRESSION zstd)""")
