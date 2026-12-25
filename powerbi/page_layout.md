# Report page layout spec

Canvas 16:9 (1280 x 720). One slicer row across the top of every page:
`DimDate` (between, Year-Month), `DimCustomer[customer_state]` or `FactOrders[customer_state]`
(dropdown), `DimProduct[category]` (dropdown, search on). Sync slicers across pages.
Use one accent color for "current" values and one contrasting color for "late"/"risk".

## Page 1 - Executive overview

| Area            | Visual                     | Fields / measures                                              |
|-----------------|----------------------------|----------------------------------------------------------------|
| Top row (5)     | Card x5                    | Total Revenue, Orders, Customers, Avg Order Value, Avg Review Score |
| Middle left 2/3 | Column chart               | X: DimDate Year > Month hierarchy (drill enabled); Y: Total Revenue; tooltip: Orders, Revenue MoM % |
| Middle right 1/3| Line chart                 | X: Year-Month; Y: Avg Order Value                              |
| Bottom left     | Bar chart (top 10)         | Category vs Category Revenue (Top N filter = 10)               |
| Bottom right    | Filled map or bar chart    | customer_state vs Total Revenue; tooltip: Late Delivery %       |

## Page 2 - Customer retention (cohorts)

| Area        | Visual        | Fields / measures                                                     |
|-------------|---------------|-----------------------------------------------------------------------|
| Top row     | Card x3       | Customers, Repeat Customers, Repeat Customer %                        |
| Main        | Matrix        | Rows First Purchase Month, Columns Month Number (0-12), Values Retention %; background color scale |
| Right strip | Line chart    | X: Month Number (1-12), Y: Retention % averaged across cohorts        |
| Text box    | Narrative     | "Read across a row to follow one acquisition month."                 |

## Page 3 - RFM segments

| Area        | Visual                 | Fields / measures                                              |
|-------------|------------------------|----------------------------------------------------------------|
| Left        | Clustered bar          | segment vs % of Customers and % of Revenue                     |
| Right top   | Table                  | segment, Segment Customers, Segment Revenue, Avg Recency (days), Avg Monetary |
| Right bottom| Scatter                | X Avg Recency, Y Avg Monetary, size Segment Customers, legend segment |
| Drill-through | Page "Segment detail" | drill-through field `DimCustomer[segment]`: table of customers (id, R/F/M, monetary, state) |

## Page 4 - Delivery & satisfaction

| Area        | Visual          | Fields / measures                                                   |
|-------------|-----------------|---------------------------------------------------------------------|
| Top row     | Card x4         | Late Delivery %, Avg Review (On time), Avg Review (Late), Review Gap |
| Main left   | Column chart    | delivery bucket (days late bands) vs Avg Review Score; tooltip % 1-2 Star, Orders |
| Main right  | Bar chart       | customer_state vs Late Delivery % (sorted desc)                      |
| Bottom      | Line chart      | Year-Month vs Late Delivery % and (separate visual) Avg Review Score - do not combine on a dual axis |

Days-late band column (FactOrders) to match `sql/analysis/06_delivery_vs_review.sql`:

```DAX
Delivery Bucket =
SWITCH ( TRUE (),
    ISBLANK ( FactOrders[order_delivered_customer_date] ), BLANK (),
    FactOrders[DaysLate] <= -7, "1. 7+ days early",
    FactOrders[DaysLate] <= 0,  "2. 0-6 days early / on time",
    FactOrders[DaysLate] <= 3,  "3. 1-3 days late",
    FactOrders[DaysLate] <= 7,  "4. 4-7 days late",
    FactOrders[DaysLate] <= 14, "5. 8-14 days late",
    "6. 15+ days late" )
```

## Interactions & drill-downs

- Revenue column chart: drill Year -> Quarter -> Month -> Date.
- State visual: drill customer_state -> customer_city (add `customer_city` to FactOrders from `olist.customers` if needed).
- Category bar: drill-through to a "Category detail" page (products, sellers, avg review).
- Turn off cross-highlighting from KPI cards; keep cross-filter on charts.
