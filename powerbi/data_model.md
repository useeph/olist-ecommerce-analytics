# Power BI data model

Two ways to feed the report. Option A is fastest and needs only the exported CSVs;
Option B is a proper star schema straight from PostgreSQL and is what enables real
drill-downs (state -> city, category -> product, year -> month -> day).

## Option A - CSV import (outputs/)

| Table (file)                     | Grain                         | Key columns                              |
|----------------------------------|-------------------------------|------------------------------------------|
| `kpi_summary.csv`                | 1 row                         | -                                        |
| `monthly_revenue.csv`            | month                         | `order_month` (date)                     |
| `cohort_retention.csv`           | cohort month x month number   | `cohort_month`, `month_number`           |
| `rfm_customers.csv`              | unique customer               | `customer_unique_id`, `segment`          |
| `rfm_segment_summary.csv`        | segment                       | `segment`                                |
| `delivery_vs_review.csv`         | delivery bucket               | `delivery_bucket`                        |
| `late_vs_ontime_summary.csv`     | late / on-time                | `delivery_status`                        |
| `revenue_by_category.csv`        | product category              | `category`                               |
| `revenue_by_state.csv`           | customer state                | `customer_state`                         |

Relationships (Option A):

- `DimDate[Date]` 1 -> * `monthly_revenue[order_month]` (single direction).
- `rfm_segment_summary[segment]` 1 -> * `rfm_customers[segment]` (single direction).
- Everything else is a standalone table; no relationships needed.

Set data types in Power Query: dates as **Date**, money columns as **Fixed decimal number**,
`*_pct` columns as **Decimal number** (they are already 0-100, so format as number with a "%"
suffix or divide by 100 and use the Percentage format - pick one and be consistent).

## Option B - PostgreSQL star schema (recommended)

Connect with **Get Data -> PostgreSQL database**, server `localhost:55433`, database `olist`
(user/password `olist`/`olist` unless changed in `.env`). Import mode is fine (the whole
dataset is ~100k orders). Load:

| Power BI table   | Source                                                         | Role      |
|------------------|----------------------------------------------------------------|-----------|
| `FactOrders`     | `olist.v_order_value`                                          | fact (1 row per valid order) |
| `FactItems`      | `olist.order_items`                                            | fact (1 row per order line)  |
| `FactReviews`    | `olist.order_reviews`                                          | fact (1 row per review)      |
| `DimCustomer`    | `olist.v_rfm_customers` (one row per `customer_unique_id`)     | dimension |
| `DimProduct`     | `olist.products` LEFT JOIN `olist.product_category_translation`| dimension |
| `DimSeller`      | `olist.sellers`                                                | dimension |
| `DimDate`        | DAX calendar table (see `dax_measures.md`)                     | dimension |

Suggested native query for `DimProduct`:

```sql
SELECT p.product_id,
       coalesce(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       p.product_weight_g
FROM olist.products p
LEFT JOIN olist.product_category_translation t USING (product_category_name);
```

Add a calculated column on `FactOrders` (Power Query or DAX):

```DAX
OrderDate  = DATEVALUE ( FactOrders[order_purchase_timestamp] )
DaysLate   = DATEDIFF ( FactOrders[order_estimated_delivery_date], FactOrders[order_delivered_customer_date], DAY )
IsLate     = IF ( NOT ISBLANK ( FactOrders[order_delivered_customer_date] ) && FactOrders[DaysLate] > 0, "Late", "On time / early" )
```

Relationships (all single-direction, many-to-one):

```
DimDate[Date]                    1 ── * FactOrders[OrderDate]
DimCustomer[customer_unique_id]  1 ── * FactOrders[customer_unique_id]
FactOrders[order_id]             1 ── * FactItems[order_id]
FactOrders[order_id]             1 ── * FactReviews[order_id]
DimProduct[product_id]           1 ── * FactItems[product_id]
DimSeller[seller_id]             1 ── * FactItems[seller_id]
```

`FactOrders -> FactItems` is a fact-to-fact link; keep filter direction single
(FactOrders filters FactItems) so date/customer slicers flow to items. Mark `DimDate` as
the date table. Hide all key columns from report view.

Note: `FactOrders` already excludes canceled/unavailable orders (see `sql/views.sql`). Items and
reviews of excluded orders are dropped by the relationship when filtered by FactOrders; to be
strict, filter `FactItems`/`FactReviews` in Power Query with an inner merge on `FactOrders[order_id]`.
