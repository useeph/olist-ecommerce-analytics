-- RFM segment sizes and value.
SELECT
    segment,
    count(*)                                                     AS customers,
    round(100.0 * count(*) / sum(count(*)) OVER (), 2)           AS pct_customers,
    round(sum(monetary), 2)                                      AS revenue,
    round(100.0 * sum(monetary) / sum(sum(monetary)) OVER (), 2) AS pct_revenue,
    round(avg(recency_days), 1)                                  AS avg_recency_days,
    round(avg(frequency), 3)                                     AS avg_frequency,
    round(avg(monetary), 2)                                      AS avg_monetary
FROM olist.v_rfm_customers
GROUP BY segment
ORDER BY revenue DESC;
