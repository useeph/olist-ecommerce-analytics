-- Monthly revenue trend with month-over-month growth.
-- Revenue = item price + freight on valid (non canceled/unavailable) orders.
WITH m AS (
    SELECT
        order_month,
        count(*)                           AS orders,
        count(DISTINCT customer_unique_id) AS customers,
        sum(item_revenue)                  AS item_revenue,
        sum(freight_revenue)               AS freight_revenue,
        sum(order_revenue)                 AS revenue
    FROM olist.v_order_value
    GROUP BY order_month
)
SELECT
    order_month,
    orders,
    customers,
    round(item_revenue, 2)                                   AS item_revenue,
    round(freight_revenue, 2)                                AS freight_revenue,
    round(revenue, 2)                                        AS revenue,
    round(revenue / orders, 2)                               AS avg_order_value,
    round(100.0 * (revenue - lag(revenue) OVER w) / nullif(lag(revenue) OVER w, 0), 2)
                                                             AS revenue_mom_pct,
    round(sum(revenue) OVER w, 2)                            AS cumulative_revenue
FROM m
WINDOW w AS (ORDER BY order_month)
ORDER BY order_month;
