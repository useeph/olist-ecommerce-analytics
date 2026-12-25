"""Shared DB connection helpers (reads PG* env vars, optional .env file)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


_load_dotenv()

PG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", "55433")),
    "user": os.getenv("PGUSER", "olist"),
    "password": os.getenv("PGPASSWORD", "olist"),
    "dbname": os.getenv("PGDATABASE", "olist"),
}


def psycopg_conn():
    import psycopg

    return psycopg.connect(**PG)


def sqlalchemy_url() -> str:
    return (
        f"postgresql+psycopg://{PG['user']}:{PG['password']}"
        f"@{PG['host']}:{PG['port']}/{PG['dbname']}"
    )
