-- Cohort retention by first-purchase month (customer_unique_id = a person).
-- month_number 0 = acquisition month; retention_pct = active customers / cohort size.
WITH first_purchase AS (
    SELECT customer_unique_id, min(order_month) AS cohort_month
    FROM olist.v_order_value
    GROUP BY customer_unique_id
),
activity AS (
    SELECT DISTINCT
        v.customer_unique_id,
        f.cohort_month,
        ((extract(year FROM v.order_month) - extract(year FROM f.cohort_month)) * 12
         + extract(month FROM v.order_month) - extract(month FROM f.cohort_month))::int AS month_number
    FROM olist.v_order_value v
    JOIN first_purchase f USING (customer_unique_id)
),
cohort_size AS (
    SELECT cohort_month, count(*) AS cohort_customers
    FROM first_purchase
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    a.month_number,
    count(*)                                              AS active_customers,
    cs.cohort_customers,
    round(100.0 * count(*) / cs.cohort_customers, 3)      AS retention_pct
FROM activity a
JOIN cohort_size cs USING (cohort_month)
GROUP BY a.cohort_month, a.month_number, cs.cohort_customers
ORDER BY a.cohort_month, a.month_number;
