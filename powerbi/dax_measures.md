# DAX measures

Create a blank table named `_Measures` (Enter Data -> one empty column, then delete it) and put
all measures there. Measures below assume the **Option B** star schema from `data_model.md`;
Option A equivalents are at the end.

## Date table

```DAX
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2016, 9, 1 ), DATE ( 2018, 10, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "Year-Month", FORMAT ( [Date], "YYYY-MM" ),
    "Month Start", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 )
)
```

Sort `Month` by `Month Number`. Hierarchy: Year > Quarter > Month > Date (used for drill-down).

## KPI cards

```DAX
Total Revenue      = SUM ( FactOrders[order_revenue] )
Item Revenue       = SUM ( FactOrders[item_revenue] )
Freight Revenue    = SUM ( FactOrders[freight_revenue] )
Orders             = DISTINCTCOUNT ( FactOrders[order_id] )
Customers          = DISTINCTCOUNT ( FactOrders[customer_unique_id] )
Avg Order Value    = DIVIDE ( [Total Revenue], [Orders] )
Items per Order    = DIVIDE ( SUM ( FactOrders[item_count] ), [Orders] )
Avg Review Score   = AVERAGE ( FactReviews[review_score] )

Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( FactOrders[customer_unique_id] ),
        CALCULATE ( DISTINCTCOUNT ( FactOrders[order_id] ) ) > 1
    )
)
Repeat Customer % = DIVIDE ( [Repeat Customers], [Customers] )
```

## Trend / time intelligence

```DAX
Revenue PM         = CALCULATE ( [Total Revenue], DATEADD ( DimDate[Date], -1, MONTH ) )
Revenue MoM %      = DIVIDE ( [Total Revenue] - [Revenue PM], [Revenue PM] )
Revenue PY         = CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
Revenue YoY %      = DIVIDE ( [Total Revenue] - [Revenue PY], [Revenue PY] )
Revenue YTD        = TOTALYTD ( [Total Revenue], DimDate[Date] )
Revenue 3M Avg     =
    AVERAGEX (
        DATESINPERIOD ( DimDate[Date], MAX ( DimDate[Date] ), -3, MONTH ),
        CALCULATE ( [Total Revenue] )
    )
```

Note: the dataset has only a handful of orders in Sep-Dec 2016 and Sep-2018, so MoM/YoY %
around those edges are meaningless; add a page-level filter `DimDate[Date]` between
2017-01-01 and 2018-08-31 on trend pages.

## Delivery & reviews

```DAX
Delivered Orders   = CALCULATE ( [Orders], FactOrders[order_status] = "delivered",
                                 NOT ISBLANK ( FactOrders[order_delivered_customer_date] ) )
Late Orders        = CALCULATE ( [Delivered Orders], FactOrders[IsLate] = "Late" )
Late Delivery %    = DIVIDE ( [Late Orders], [Delivered Orders] )
Avg Days Late (late only) = CALCULATE ( AVERAGE ( FactOrders[DaysLate] ), FactOrders[IsLate] = "Late" )
Avg Review (Late)    = CALCULATE ( [Avg Review Score], FactOrders[IsLate] = "Late" )
Avg Review (On time) = CALCULATE ( [Avg Review Score], FactOrders[IsLate] = "On time / early" )
Review Gap           = [Avg Review (On time)] - [Avg Review (Late)]
% 1-2 Star           = DIVIDE ( CALCULATE ( COUNTROWS ( FactReviews ), FactReviews[review_score] <= 2 ),
                                COUNTROWS ( FactReviews ) )
```

## Cohort matrix

Calculated columns on `DimCustomer` are the simplest route:

```DAX
-- DimCustomer calculated columns
First Purchase Month =
    VAR d = CALCULATE ( MIN ( FactOrders[OrderDate] ) )
    RETURN DATE ( YEAR ( d ), MONTH ( d ), 1 )

-- FactOrders calculated column
Month Number =
    VAR cohort = RELATED ( DimCustomer[First Purchase Month] )
    RETURN ( YEAR ( FactOrders[OrderDate] ) - YEAR ( cohort ) ) * 12
           + MONTH ( FactOrders[OrderDate] ) - MONTH ( cohort )
```

Measures:

```DAX
Cohort Size =
    CALCULATE ( [Customers], FactOrders[Month Number] = 0, ALL ( FactOrders[Month Number] ) )
Active Customers = [Customers]
Retention %      = DIVIDE ( [Active Customers], [Cohort Size] )
```

Matrix visual: Rows = `DimCustomer[First Purchase Month]`, Columns = `FactOrders[Month Number]`,
Values = `Retention %`; conditional formatting -> background color scale (single hue).
Filter `Month Number` to 0-12 and hide month 0 if you want only returning share.

## Segment views (RFM)

`DimCustomer` (from `v_rfm_customers`) already carries `r_score`, `f_score`, `m_score`, `segment`.

```DAX
Segment Customers  = DISTINCTCOUNT ( DimCustomer[customer_unique_id] )
Segment Revenue    = SUM ( DimCustomer[monetary] )
% of Customers     = DIVIDE ( [Segment Customers], CALCULATE ( [Segment Customers], ALL ( DimCustomer[segment] ) ) )
% of Revenue       = DIVIDE ( [Segment Revenue],   CALCULATE ( [Segment Revenue],   ALL ( DimCustomer[segment] ) ) )
Avg Recency (days) = AVERAGE ( DimCustomer[recency_days] )
Avg Monetary       = AVERAGE ( DimCustomer[monetary] )
```

## Drill-down helpers

```DAX
Top Category Revenue Rank =
    RANKX ( ALL ( DimProduct[category] ), CALCULATE ( SUM ( FactItems[price] ) ), , DESC )
Category Revenue = SUM ( FactItems[price] ) + SUM ( FactItems[freight_value] )
Seller Count     = DISTINCTCOUNT ( FactItems[seller_id] )
```

## Option A (CSV-only) equivalents

```DAX
Total Revenue    = SUM ( monthly_revenue[revenue] )
Orders           = SUM ( monthly_revenue[orders] )
Avg Order Value  = DIVIDE ( [Total Revenue], [Orders] )
Revenue MoM %    = DIVIDE ( SUM ( monthly_revenue[revenue_mom_pct] ), 100 )   -- single month context only
Retention %      = DIVIDE ( AVERAGE ( cohort_retention[retention_pct] ), 100 )
Late Delivery %  = DIVIDE ( CALCULATE ( SUM ( late_vs_ontime_summary[orders] ), late_vs_ontime_summary[delivery_status] = "Late" ),
                            SUM ( late_vs_ontime_summary[orders] ) )
Segment Customers = COUNTROWS ( rfm_customers )
Segment Revenue   = SUM ( rfm_customers[monetary] )
```

Note: `Total Customers` cannot be summed from monthly rows (a customer can buy in several months);
use `kpi_summary[total_customers]` for the card in Option A.
