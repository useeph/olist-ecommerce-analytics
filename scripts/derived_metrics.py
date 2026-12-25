"""Compute a few headline figures from outputs/*.csv used in reports/findings.md.

Writes outputs/derived_metrics.csv (metric, value, note) so every number in the
findings is traceable to code.
"""
from __future__ import annotations

import pandas as pd

from db import ROOT

OUT = ROOT / "outputs"


def main() -> None:
    rows: list[tuple[str, float, str]] = []

    m = pd.read_csv(OUT / "monthly_revenue.csv", parse_dates=["order_month"])
    jan_aug = lambda y: m[(m.order_month >= f"{y}-01-01") & (m.order_month <= f"{y}-08-01")].revenue.sum()
    a, b = jan_aug(2017), jan_aug(2018)
    rows += [
        ("revenue_jan_aug_2017", round(a, 2), "BRL, valid orders"),
        ("revenue_jan_aug_2018", round(b, 2), "BRL, valid orders"),
        ("revenue_growth_jan_aug_yoy_pct", round(100 * (b / a - 1), 2), "2018 vs 2017, same months"),
        ("revenue_2017_full_year", round(m[m.order_month.dt.year == 2017].revenue.sum(), 2), "BRL"),
    ]
    peak = m.loc[m.revenue.idxmax()]
    rows.append(("peak_month_revenue", round(peak.revenue, 2), f"peak month {peak.order_month:%Y-%m}"))

    c = pd.read_csv(OUT / "cohort_retention.csv", parse_dates=["cohort_month"])
    c = c[(c.cohort_month >= "2017-01-01") & (c.cohort_month <= "2018-07-01")]
    sizes = c[c.month_number == 0].set_index("cohort_month").cohort_customers
    m1 = c[c.month_number == 1].set_index("cohort_month").active_customers.reindex(sizes.index).fillna(0)
    rows.append(("weighted_month1_retention_pct", round(100 * m1.sum() / sizes.sum(), 3),
                 f"cohorts 2017-01..2018-07 ({len(sizes)} cohorts), weighted by cohort size"))

    cat = pd.read_csv(OUT / "revenue_by_category.csv")
    rows += [
        ("top3_categories_revenue_share_pct", round(100 * cat.revenue.head(3).sum() / cat.revenue.sum(), 2),
         ", ".join(cat.category.head(3))),
        ("top10_categories_revenue_share_pct", round(100 * cat.revenue.head(10).sum() / cat.revenue.sum(), 2),
         f"of {len(cat)} categories"),
    ]

    s = pd.read_csv(OUT / "revenue_by_state.csv")
    rows += [
        ("top_state_revenue_share_pct", round(100 * s.revenue.iloc[0] / s.revenue.sum(), 2), s.customer_state.iloc[0]),
        ("top3_states_revenue_share_pct", round(100 * s.revenue.head(3).sum() / s.revenue.sum(), 2),
         ", ".join(s.customer_state.head(3))),
    ]
    worst = s.sort_values("late_delivery_pct", ascending=False).iloc[0]
    rows.append(("highest_state_late_delivery_pct", worst.late_delivery_pct, worst.customer_state))

    df = pd.DataFrame(rows, columns=["metric", "value", "note"])
    df.to_csv(OUT / "derived_metrics.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
