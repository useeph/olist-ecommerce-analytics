-- Late delivery vs review score, by days late/early bucket.
-- Scope: delivered orders with an actual delivery date and at least one review.
-- days_late = delivered date - estimated date in calendar days (<= 0 means on time or early).
-- Orders with several reviews use the average of their scores.
WITH reviews AS (
    SELECT order_id, avg(review_score) AS review_score
    FROM olist.order_reviews
    GROUP BY order_id
),
d AS (
    SELECT
        v.order_id,
        (v.order_delivered_customer_date::date - v.order_estimated_delivery_date::date) AS days_late,
        r.review_score
    FROM olist.v_order_value v
    JOIN reviews r USING (order_id)
    WHERE v.order_status = 'delivered'
      AND v.order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN days_late <= -7 THEN '1. 7+ days early'
        WHEN days_late <= 0  THEN '2. 0-6 days early / on time'
        WHEN days_late <= 3  THEN '3. 1-3 days late'
        WHEN days_late <= 7  THEN '4. 4-7 days late'
        WHEN days_late <= 14 THEN '5. 8-14 days late'
        ELSE                      '6. 15+ days late'
    END                                                 AS delivery_bucket,
    bool_or(days_late > 0)                              AS is_late,
    count(*)                                            AS orders,
    round(100.0 * count(*) / sum(count(*)) OVER (), 2)  AS pct_orders,
    round(avg(review_score), 3)                         AS avg_review_score,
    round(100.0 * avg((review_score <= 2)::int), 2)     AS pct_1_2_star,
    round(100.0 * avg((review_score = 5)::int), 2)      AS pct_5_star
FROM d
GROUP BY 1
ORDER BY 1;
