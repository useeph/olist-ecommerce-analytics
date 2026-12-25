-- Customer-level RFM scores and named segment (one row per unique customer).
-- Scoring/segment logic lives in sql/views.sql (olist.v_rfm_customers).
SELECT
    customer_unique_id,
    recency_days,
    frequency,
    round(monetary, 2) AS monetary,
    r_score,
    f_score,
    m_score,
    rfm_cell,
    segment
FROM olist.v_rfm_customers
ORDER BY customer_unique_id;
