import sqlite3
from pathlib import Path

from .config import DB_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS sales_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    store_key TEXT,
    product_key TEXT,
    category TEXT,
    sales_value REAL NOT NULL,
    quantity REAL,
    price REAL,
    discount REAL,
    profit REAL,
    city TEXT,
    region TEXT,
    raw_source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS forecast_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT,
    target_column TEXT,
    aggregation_level TEXT,
    train_start TEXT,
    train_end TEXT,
    test_start TEXT,
    test_end TEXT,
    mae REAL,
    rmse REAL,
    mape REAL,
    r2 REAL,
    bias REAL,
    rows_used INTEGER,
    feature_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS forecast_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER,
    date TEXT,
    store_key TEXT,
    product_key TEXT,
    forecast_value REAL,
    lower_bound REAL,
    upper_bound REAL,
    model_name TEXT
);

CREATE TABLE IF NOT EXISTS inventory_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store_key TEXT,
    product_key TEXT,
    current_stock REAL,
    lead_time_days INTEGER,
    forecast_demand REAL,
    safety_stock REAL,
    reorder_point REAL,
    reorder_quantity REAL,
    stockout_risk TEXT,
    overstock_risk TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)

