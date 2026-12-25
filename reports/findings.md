# Olist e-commerce: key findings

*One-page summary for non-technical readers. Every number comes from the query outputs in
`outputs/` (produced by `make all` on the public Olist dataset, Sep 2016 - Sep 2018). Revenue =
product price + freight, in Brazilian reais (R$), counting all orders except canceled/unavailable
ones. Statements marked "(interpretation)" are reasoned guesses, not measured facts.*

## The business at a glance

- **98,199 orders** from **94,983 unique customers**, totalling **R$15.74M** in revenue
  (R$13.49M products + R$2.25M freight). The average order was **R$160.29**.
- **Growth was strong, then flattened.** January-August 2018 revenue was **R$8.60M vs R$3.58M**
  in the same months of 2017 (**+140%**). But through 2018 monthly revenue stayed in a band of
  roughly R$1.0-1.16M rather than continuing to climb.
- **The single biggest month was November 2017** (R$1.17M, 7,421 orders, +53% vs October) -
  very likely the Black Friday effect (interpretation).
- **Sales are concentrated.** Sao Paulo state alone produces **37%** of revenue; SP, RJ and MG
  together produce **63%**. The top 10 of 74 product categories bring **62%** of revenue
  (led by health & beauty, watches & gifts, bed/bath/table).

## Customers almost never come back

- Only **2,887 customers (3.0%)** placed more than one order in two years.
- On average just **0.48%** of a month's new customers buy again the following month, and
  no cohort with meaningful size gets above 1% in any later month (see `figures/cohort_retention.png`).
- **So what:** growth has come almost entirely from acquiring new buyers. Even a small
  improvement in repeat purchasing would be a large lever (interpretation).

## Who the valuable customers are (RFM segments)

| Segment | Share of customers | Share of revenue |
|---|---|---|
| Champions (recent, high spend) | 16.3% | 30.4% |
| Cannot Lose Them (high spend, last order ~400 days before data end on average) | 15.5% | 29.1% |
| Loyal Customers | 20.2% | 21.8% |
| All other five segments combined | 48.0% | 18.6% |

- About **a third of customers (31.8%) generate 59.5% of revenue.**
- Half of that value sits in "Cannot Lose Them": big spenders who have not bought for
  over a year - the obvious target for win-back campaigns (interpretation).
- Caveat: because almost everyone buys once, the segments mainly reflect **how recently**
  and **how much** a customer spent, not how often.

## Late deliveries destroy customer satisfaction

| | Orders | Avg review (1-5) | 1-2 star reviews | 5-star reviews |
|---|---|---|---|---|
| On time / early | 89,443 (93.3%) | **4.29** | 9.2% | 62.2% |
| Late | 6,381 (6.7%) | **2.27** | 62.4% | 16.5% |

- A late order scores **2 full points lower** on average. Damage grows with the delay:
  1-3 days late averages 3.29, 4-7 days late 2.11, and 8+ days late about 1.7.
- **79%** of orders arrived 7+ days *earlier* than promised, which suggests delivery
  estimates are deliberately padded (interpretation).
- Lateness is regional: **AL (21.4%)** and **MA (17.4%)** have the highest late-delivery rates,
  and Rio de Janeiro (12.1%) is far worse than Sao Paulo (4.5%) despite being the #2 market.

## Suggested next steps (interpretation)

1. Win-back offers for "Cannot Lose Them"; post-purchase follow-ups for first-time buyers.
2. Investigate logistics in RJ and the North-East states; given the rating gap above, fewer
   late orders should lift ratings noticeably.
3. Plan capacity and stock around November peaks.

*Limitations: two years of data with very thin coverage before Jan 2017 and after Aug 2018;
"customer" = Olist's `customer_unique_id`; the delivery-review link is a strong association,
not proven cause.*
