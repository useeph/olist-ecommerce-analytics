"""Download the Olist Brazilian E-Commerce dataset (9 CSVs) into data/raw/.

Sources:
  github (default) - Olist's own public repo `olist/work-at-olist-data`, which
                     hosts the same 9 CSVs published on Kaggle.
  kaggle           - Kaggle API dataset `olistbr/brazilian-ecommerce`.
                     Requires KAGGLE_USERNAME and KAGGLE_KEY env vars
                     (or ~/.kaggle/kaggle.json).

Usage:
  python scripts/download_data.py [--source github|kaggle] [--force]
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

GITHUB_BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
KAGGLE_URL = "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"


def _kaggle_creds() -> tuple[str, str]:
    user, key = os.getenv("KAGGLE_USERNAME"), os.getenv("KAGGLE_KEY")
    if user and key:
        return user, key
    cfg = Path.home() / ".kaggle" / "kaggle.json"
    if cfg.exists():
        data = json.loads(cfg.read_text())
        return data["username"], data["key"]
    sys.exit("Kaggle credentials not found: set KAGGLE_USERNAME/KAGGLE_KEY or ~/.kaggle/kaggle.json")


def download_github(force: bool) -> None:
    for name in FILES:
        dest = RAW_DIR / name
        if dest.exists() and not force:
            print(f"skip   {name} (exists)")
            continue
        print(f"fetch  {name} ...", flush=True)
        with requests.get(GITHUB_BASE + name, stream=True, timeout=120) as r:
            r.raise_for_status()
            tmp = dest.with_suffix(".part")
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
            tmp.replace(dest)
        print(f"saved  {name} ({dest.stat().st_size:,} bytes)")


def download_kaggle(force: bool) -> None:
    if all((RAW_DIR / f).exists() for f in FILES) and not force:
        print("all files present; use --force to re-download")
        return
    user, key = _kaggle_creds()
    token = base64.b64encode(f"{user}:{key}".encode()).decode()
    print("fetch  olistbr/brazilian-ecommerce (zip) from Kaggle API ...", flush=True)
    r = requests.get(KAGGLE_URL, headers={"Authorization": f"Basic {token}"}, timeout=300)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        for member in zf.namelist():
            if Path(member).name in FILES:
                (RAW_DIR / Path(member).name).write_bytes(zf.read(member))
                print(f"saved  {Path(member).name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["github", "kaggle"], default="github")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (download_kaggle if args.source == "kaggle" else download_github)(args.force)
    missing = [f for f in FILES if not (RAW_DIR / f).exists()]
    if missing:
        sys.exit(f"missing files: {missing}")
    print("done: all 9 CSVs in", RAW_DIR)


if __name__ == "__main__":
    main()
