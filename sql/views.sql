-- Reusable analytical views. Power BI can also connect to these directly.
SET search_path TO olist;

-- One row per order that represents a real sale (excludes canceled / unavailable),
-- with item revenue, freight, and the person-level customer key.
CREATE OR REPLACE VIEW v_order_value AS
SELECT
    o.order_id,
    c.customer_unique_id,
    c.customer_state,
    o.order_status,
    o.order_purchase_timestamp,
    date_trunc('month', o.order_purchase_timestamp)::date AS order_month,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    i.item_count,
    i.item_revenue,
    i.freight_revenue,
    i.item_revenue + i.freight_revenue AS order_revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN (
    SELECT order_id,
           count(*)           AS item_count,
           sum(price)         AS item_revenue,
           sum(freight_value) AS freight_revenue
    FROM order_items
    GROUP BY order_id
) i ON i.order_id = o.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable');

-- RFM scores per unique customer.
-- Reference date = day after the last purchase in the dataset.
-- NOTE: ~97% of customers buy once, so frequency has massive ties. F is NTILE over
-- (frequency, monetary) so ties are broken deterministically by spend; this is
-- documented in the README as a known limitation of RFM on this dataset.
CREATE OR REPLACE VIEW v_rfm_customers AS
WITH ref AS (
    SELECT (max(order_purchase_timestamp)::date + 1) AS ref_date FROM v_order_value
),
base AS (
    SELECT
        v.customer_unique_id,
        (SELECT ref_date FROM ref) - max(v.order_purchase_timestamp)::date AS recency_days,
        count(DISTINCT v.order_id)                                          AS frequency,
        sum(v.order_revenue)                                                AS monetary
    FROM v_order_value v
    GROUP BY v.customer_unique_id
),
scored AS (
    SELECT
        b.*,
        NTILE(5) OVER (ORDER BY recency_days DESC)         AS r_score,  -- recent = 5
        NTILE(5) OVER (ORDER BY frequency, monetary)       AS f_score,
        NTILE(5) OVER (ORDER BY monetary)                  AS m_score
    FROM base b
)
SELECT
    s.*,
    concat(r_score, f_score, m_score) AS rfm_cell,
    CASE
        WHEN r_score >= 4 AND (f_score + m_score) / 2.0 >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND (f_score + m_score) / 2.0 >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4                                    THEN 'Recent Customers'
        WHEN r_score  = 3                                    THEN 'Promising'
        WHEN r_score <= 2 AND (f_score + m_score) / 2.0 >= 4 THEN 'Cannot Lose Them'
        WHEN r_score <= 2 AND (f_score + m_score) / 2.0 >= 3 THEN 'At Risk'
        WHEN r_score  = 2                                    THEN 'Hibernating'
        ELSE 'Lost'
    END AS segment
FROM scored s;
