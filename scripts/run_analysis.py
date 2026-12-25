"""Create analytical views, run every sql/analysis/*.sql file, export results to outputs/.

Output file name = SQL file name without the numeric prefix, e.g.
sql/analysis/02_monthly_revenue.sql -> outputs/monthly_revenue.csv
"""
from __future__ import annotations

import re
import time

import pandas as pd
from sqlalchemy import create_engine, text

from db import ROOT, psycopg_conn, sqlalchemy_url

SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    engine = create_engine(sqlalchemy_url())
    # plain psycopg (no params) so '%' in SQL comments is not treated as a placeholder
    with psycopg_conn() as conn:
        conn.execute((SQL_DIR / "views.sql").read_text())
    print("views created")

    for path in sorted((SQL_DIR / "analysis").glob("*.sql")):
        name = re.sub(r"^\d+_", "", path.stem)
        t0 = time.perf_counter()
        with engine.connect() as conn:
            df = pd.read_sql(text(path.read_text()), conn)
        out = OUT_DIR / f"{name}.csv"
        df.to_csv(out, index=False)
        print(f"{path.name:<32} -> outputs/{out.name:<28} {len(df):>7,} rows  {time.perf_counter() - t0:5.1f}s")


if __name__ == "__main__":
    main()
