"""Render preview charts (PNG) from the CSVs in outputs/ into reports/figures/.

These are static previews of the Power BI visuals, generated only from real query output.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

from db import ROOT

OUT = ROOT / "outputs"
FIG = ROOT / "reports" / "figures"

BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def monthly_revenue() -> None:
    df = pd.read_csv(OUT / "monthly_revenue.csv", parse_dates=["order_month"])
    # 2016 months and Sep-2018 have only a handful of orders (dataset edges); show 2017-01..2018-08.
    df = df[(df.order_month >= "2017-01-01") & (df.order_month <= "2018-08-01")]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(df.order_month, df.revenue / 1e6, width=22, color=BLUE)
    ax.set_title("Monthly revenue (BRL millions), Jan 2017 - Aug 2018")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("%.1f"))
    ax.set_ylim(0, df.revenue.max() / 1e6 * 1.12)
    ax.grid(axis="x", visible=False)
    peak = df.loc[df.revenue.idxmax()]
    ax.annotate(f"{peak.order_month:%b %Y}: {peak.revenue / 1e6:.2f}M",
                (peak.order_month, peak.revenue / 1e6), xytext=(0, 6),
                textcoords="offset points", ha="center", color=INK2)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(FIG / "monthly_revenue.png", dpi=150)
    plt.close(fig)


def cohort_heatmap() -> None:
    df = pd.read_csv(OUT / "cohort_retention.csv", parse_dates=["cohort_month"])
    df = df[(df.cohort_month >= "2017-01-01") & (df.month_number.between(1, 12))]
    m = df.pivot(index="cohort_month", columns="month_number", values="retention_pct")
    m = m.reindex(columns=range(1, 13))
    fig, ax = plt.subplots(figsize=(10, 6.5))
    im = ax.imshow(m.values, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(12), [str(c) for c in m.columns])
    ax.set_yticks(range(len(m)), [d.strftime("%Y-%m") for d in m.index])
    ax.set_xlabel("Months since first purchase")
    ax.set_title("Cohort retention (% of cohort purchasing again), months 1-12")
    ax.grid(False)
    vmax = np.nanmax(m.values)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if v > vmax * 0.6 else INK)
    cb = fig.colorbar(im, ax=ax, shrink=0.8)
    cb.set_label("retention %")
    fig.tight_layout()
    fig.savefig(FIG / "cohort_retention.png", dpi=150)
    plt.close(fig)


def rfm_segments() -> None:
    df = pd.read_csv(OUT / "rfm_segment_summary.csv").sort_values("pct_revenue")
    y = np.arange(len(df))
    h = 0.38
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.barh(y + h / 2, df.pct_customers, height=h - 0.03, color=BLUE, label="% of customers")
    ax.barh(y - h / 2, df.pct_revenue, height=h - 0.03, color=ORANGE, label="% of revenue")
    ax.set_yticks(y, df.segment)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.grid(axis="y", visible=False)
    ax.set_title("RFM segments: share of customers vs share of revenue")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "rfm_segments.png", dpi=150)
    plt.close(fig)


def delivery_vs_review() -> None:
    df = pd.read_csv(OUT / "delivery_vs_review.csv")
    labels = df.delivery_bucket.str.replace(r"^\d\. ", "", regex=True)
    colors = [ORANGE if late else BLUE for late in df.is_late]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.bar(labels, df.avg_review_score, color=colors, width=0.6)
    for b, v, n in zip(bars, df.avg_review_score, df.orders):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}\n(n={n:,})",
                ha="center", va="bottom", fontsize=8, color=INK2)
    ax.set_ylim(0, 5.4)
    ax.set_ylabel("Average review score (1-5)")
    ax.grid(axis="x", visible=False)
    ax.set_title("Average review score by delivery timing vs estimate")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="On time / early"), Patch(color=ORANGE, label="Late")],
              frameon=False, loc="upper right")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(FIG / "delivery_vs_review.png", dpi=150)
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    for fn in (monthly_revenue, cohort_heatmap, rfm_segments, delivery_vs_review):
        fn()
        print("wrote", fn.__name__)


if __name__ == "__main__":
    main()
