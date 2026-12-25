-- Headline KPIs over the whole dataset (valid orders only).
WITH repeaters AS (
    SELECT customer_unique_id
    FROM olist.v_order_value
    GROUP BY customer_unique_id
    HAVING count(DISTINCT order_id) > 1
)
SELECT
    count(*)                                            AS total_orders,
    count(DISTINCT v.customer_unique_id)                AS total_customers,
    round(sum(order_revenue), 2)                        AS total_revenue,
    round(sum(item_revenue), 2)                         AS item_revenue,
    round(sum(freight_revenue), 2)                      AS freight_revenue,
    round(avg(order_revenue), 2)                        AS avg_order_value,
    min(order_purchase_timestamp)::date                 AS first_order_date,
    max(order_purchase_timestamp)::date                 AS last_order_date,
    (SELECT count(*) FROM repeaters)                    AS repeat_customers,
    round(100.0 * (SELECT count(*) FROM repeaters)
          / count(DISTINCT v.customer_unique_id), 2)    AS pct_customers_repeat
FROM olist.v_order_value v;
