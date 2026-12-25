"""Create the schema and bulk-load the 9 Olist CSVs into PostgreSQL with COPY.

Steps: schema.sql -> COPY each CSV (parents before children so FKs hold)
-> indexes.sql -> row-count check against the source CSVs.
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import pandas as pd

from db import ROOT, psycopg_conn

RAW = ROOT / "data" / "raw"
SQL = ROOT / "sql"

# (table, csv file) in FK-safe order
LOAD_ORDER = [
    ("customers", "olist_customers_dataset.csv"),
    ("sellers", "olist_sellers_dataset.csv"),
    ("product_category_translation", "product_category_name_translation.csv"),
    ("products", "olist_products_dataset.csv"),
    ("orders", "olist_orders_dataset.csv"),
    ("order_items", "olist_order_items_dataset.csv"),
    ("order_payments", "olist_order_payments_dataset.csv"),
    ("order_reviews", "olist_order_reviews_dataset.csv"),
    ("geolocation", "olist_geolocation_dataset.csv"),
]


def header(path: Path) -> list[str]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return [c.strip() for c in next(csv.reader(fh))]


def main() -> None:
    missing = [f for _, f in LOAD_ORDER if not (RAW / f).exists()]
    if missing:
        sys.exit(f"Missing CSVs in {RAW}: {missing}. Run scripts/download_data.py first.")

    with psycopg_conn() as conn:
        with conn.cursor() as cur:
            print("creating schema ...")
            cur.execute((SQL / "schema.sql").read_text())

            for table, fname in LOAD_ORDER:
                path = RAW / fname
                cols = ", ".join(header(path))
                t0 = time.perf_counter()
                with open(path, "rb") as fh:
                    if fh.read(3) != b"\xef\xbb\xbf":  # skip UTF-8 BOM if present
                        fh.seek(0)
                    with cur.copy(
                        f"COPY olist.{table} ({cols}) FROM STDIN "
                        "WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
                    ) as copy:
                        while chunk := fh.read(1 << 20):
                            copy.write(chunk)
                print(f"loaded {table:<30} in {time.perf_counter() - t0:5.1f}s")

            print("creating indexes ...")
            cur.execute((SQL / "indexes.sql").read_text())
        conn.commit()

        print("\nrow-count check (table vs CSV):")
        ok = True
        with conn.cursor() as cur:
            for table, fname in LOAD_ORDER:
                cur.execute(f"SELECT count(*) FROM olist.{table}")
                db_n = cur.fetchone()[0]
                csv_n = len(pd.read_csv(RAW / fname, usecols=[0], dtype=str))
                flag = "OK" if db_n == csv_n else "MISMATCH"
                ok &= db_n == csv_n
                print(f"  {table:<30} {db_n:>10,} {csv_n:>10,}  {flag}")
    if not ok:
        sys.exit("row-count mismatch")


if __name__ == "__main__":
    main()
