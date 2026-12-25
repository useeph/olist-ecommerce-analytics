-- Revenue, customers and late-delivery rate by customer state.
SELECT
    customer_state,
    count(*)                                   AS orders,
    count(DISTINCT customer_unique_id)         AS customers,
    round(sum(order_revenue), 2)               AS revenue,
    round(avg(order_revenue), 2)               AS avg_order_value,
    round(100.0 * avg((order_delivered_customer_date::date > order_estimated_delivery_date::date)::int)
          FILTER (WHERE order_status = 'delivered'
                    AND order_delivered_customer_date IS NOT NULL), 2) AS late_delivery_pct
FROM olist.v_order_value
GROUP BY customer_state
ORDER BY revenue DESC;
