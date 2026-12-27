-- Q1 Delivered orders after cleaning (16 weeks)
SELECT count(*) AS delivered_orders FROM orders;

-- Q2 Net GMV (GMV minus refunds) by city since launch, ranked
SELECT rank() OVER (ORDER BY sum(gmv-refund) DESC) AS rnk, city, round(sum(gmv-refund),2) AS net_gmv
FROM orders WHERE since_launch GROUP BY city ORDER BY rnk;

-- Q3 Night share of orders since launch (%)
SELECT round(100*avg(is_night::INT),2) AS night_share_pct FROM orders WHERE since_launch;

-- Q4 AOV (GMV), night vs day, since launch
SELECT if(is_night,'night','day') AS period, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;

-- Q5 On-time %, night vs day, since launch
SELECT if(is_night,'night','day') AS period, round(100*avg(on_time::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;

-- Q6 Contribution margin per order, night vs day, since launch
WITH x AS (SELECT is_night, count(*) n, sum(net_revenue-rider_cost-packaging) c FROM orders WHERE since_launch GROUP BY 1)
SELECT if(is_night,'night','day') AS period,
  round((c - if(is_night,(SELECT sum(cost) FROM store_nights),0))/n,2) AS cm_per_order
FROM x ORDER BY 1 DESC;

-- Q7 Night contribution margin per night order by city (most negative first)
WITH o AS (SELECT city, count(*) n, sum(net_revenue-rider_cost-packaging) c FROM orders WHERE since_launch AND is_night GROUP BY 1),
     s AS (SELECT city, sum(cost) store_cost FROM store_nights GROUP BY 1)
SELECT city, round((c-store_cost)/n,2) AS night_cm_per_order FROM o JOIN s USING(city) ORDER BY 2;

-- Q8 Night repeat rate (%)
WITH c AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1)
SELECT round(100*avg((n>=2)::INT),2) AS night_repeat_pct FROM c;

-- Q9 Refund rate (refunded GMV / GMV, %), by the ORIGINAL order's time
SELECT if(is_night,'night','day') AS period, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct
FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;

-- Q10 Duplicate order rows removed
SELECT (SELECT count(*) FROM std) - (SELECT count(*) FROM dedup) AS duplicate_rows;

-- Q11 Raw rows stamped in UTC
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';

-- Q12 Night orders per ASSIGNED user since launch (users with zero orders included)
WITH a AS (SELECT customer_id, experiment_group g FROM read_csv('data/experiment_assignment.csv')),
     n AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1),
     r AS (SELECT g, sum(coalesce(n,0))/count(*) AS per_user FROM a LEFT JOIN n USING(customer_id) GROUP BY g)
SELECT round(f.per_user,4) AS free_delivery, round(c.per_user,4) AS control,
       round(100*(f.per_user/c.per_user-1),2) AS lift_pct
FROM (SELECT * FROM r WHERE g='free_delivery') f, (SELECT * FROM r WHERE g='control') c;
