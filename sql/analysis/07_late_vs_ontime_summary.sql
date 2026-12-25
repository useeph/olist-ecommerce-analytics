-- Headline comparison: late vs on-time deliveries (same scope as 06).
WITH reviews AS (
    SELECT order_id, avg(review_score) AS review_score
    FROM olist.order_reviews
    GROUP BY order_id
),
d AS (
    SELECT
        (v.order_delivered_customer_date::date > v.order_estimated_delivery_date::date) AS is_late,
        r.review_score
    FROM olist.v_order_value v
    JOIN reviews r USING (order_id)
    WHERE v.order_status = 'delivered'
      AND v.order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE WHEN is_late THEN 'Late' ELSE 'On time / early' END AS delivery_status,
    count(*)                                                 AS orders,
    round(100.0 * count(*) / sum(count(*)) OVER (), 2)       AS pct_orders,
    round(avg(review_score), 3)                              AS avg_review_score,
    round(100.0 * avg((review_score <= 2)::int), 2)          AS pct_1_2_star,
    round(100.0 * avg((review_score = 5)::int), 2)           AS pct_5_star
FROM d
GROUP BY is_late
ORDER BY is_late;
