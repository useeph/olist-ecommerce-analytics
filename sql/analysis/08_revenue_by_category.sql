-- Revenue by product category (English name) for drill-downs.
SELECT
    coalesce(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
    count(DISTINCT i.order_id)               AS orders,
    count(*)                                 AS items,
    round(sum(i.price), 2)                   AS item_revenue,
    round(sum(i.price + i.freight_value), 2) AS revenue
FROM olist.order_items i
JOIN olist.v_order_value v USING (order_id)
JOIN olist.products p USING (product_id)
LEFT JOIN olist.product_category_translation t USING (product_category_name)
GROUP BY 1
ORDER BY revenue DESC;
