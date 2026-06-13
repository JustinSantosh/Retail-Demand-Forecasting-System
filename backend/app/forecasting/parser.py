from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


DATE_CANDIDATES = ["date", "sales_date", "sale_date", "order_date", "transaction_date", "invoice_date", "sales date", "order date", "transaction date"]
STORE_CANDIDATES = ["store", "store_id", "outlet", "outlet_id", "outlet_type", "branch", "city", "city_type", "region", "state", "location"]
PRODUCT_CANDIDATES = ["product", "product_name", "sub_category", "category", "category_of_goods", "product_id", "item", "item_id", "sku"]
TARGET_CANDIDATES = ["quantity", "units_sold", "sales", "total_sales", "revenue", "amount", "total_amount", "order_value", "profit"]
PRICE_CANDIDATES = ["price", "unit_price", "selling_price", "mrp"]
DISCOUNT_CANDIDATES = ["discount", "discount_percent", "discount_amount"]
PROFIT_CANDIDATES = ["profit", "margin", "profit_margin"]


@dataclass
class ParsedData:
    raw: pd.DataFrame
    records: pd.DataFrame
    detected_columns: dict[str, str | None]
    target_column: str
    target_label: str
    demo_data: bool = False
    warnings: list[str] | None = None


def normalize_column(name: str) -> str:
    return str(name).strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")


def first_match(columns: list[str], candidates: list[str]) -> str | None:
    normalized_candidates = [normalize_column(c) for c in candidates]
    for candidate in normalized_candidates:
        if candidate in columns:
            return candidate
    for col in columns:
        if any(candidate in col for candidate in normalized_candidates):
            return col
    return None


def create_demo_dataset(days: int = 180) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days, freq="D")
    cities = ["Mumbai", "Pune", "Bengaluru", "Chennai", "Hyderabad", "Delhi", "Ahmedabad", "Raipur", "Kolkata", "Jaipur"]
    categories = {
        "Dairy": ["Amul Milk"],
        "Staples": ["Aashirvaad Atta", "Tata Salt", "Fortune Oil", "Basmati Rice"],
        "Snacks": ["Parle-G", "Maggi"],
        "Beverages": ["Red Label Tea"],
        "Personal Care": ["Dettol Soap"],
        "Household": ["Surf Excel"],
    }
    rows = []
    for date in dates:
        for city in cities[:6]:
            for category, products in categories.items():
                product = rng.choice(products)
                seasonal = 1.2 if date.month in [10, 11, 12] else 1.0
                weekend = 1.18 if date.dayofweek >= 5 else 1.0
                base = {"Dairy": 85, "Staples": 70, "Snacks": 55, "Beverages": 48, "Personal Care": 35, "Household": 28}[category]
                quantity = max(1, int(rng.normal(base * seasonal * weekend, 12)))
                price = rng.uniform(28, 220)
                discount = round(float(rng.choice([0, 0.05, 0.1, 0.15], p=[0.55, 0.2, 0.18, 0.07])), 2)
                sales = round(quantity * price * (1 - discount), 2)
                rows.append(
                    {
                        "sales_date": date,
                        "city": city,
                        "region": city,
                        "product_name": product,
                        "category": category,
                        "quantity": quantity,
                        "sales": sales,
                        "price": price,
                        "discount": discount,
                        "profit": sales * rng.uniform(0.08, 0.22),
                    }
                )
    return pd.DataFrame(rows)


def load_and_parse(csv_path: Path) -> ParsedData:
    warnings: list[str] = []
    demo = not csv_path.exists()
    raw = create_demo_dataset() if demo else pd.read_csv(csv_path)
    if demo:
        warnings.append("Demo data is being used. Add indian_store_data.csv for real training.")

    raw = raw.copy()
    raw.columns = [normalize_column(c) for c in raw.columns]
    columns = list(raw.columns)
    detected = {
        "date": first_match(columns, DATE_CANDIDATES),
        "store": first_match(columns, STORE_CANDIDATES),
        "product": first_match(columns, PRODUCT_CANDIDATES),
        "category": first_match(columns, ["category", "category_of_goods", "sub_category", "product_category", "category_name"]),
        "sub_category": first_match(columns, ["sub_category", "product_category", "category_name"]),
        "sales": first_match(columns, ["sales", "total_sales", "revenue", "amount", "total_amount", "order_value"]),
        "quantity": first_match(columns, ["quantity", "units_sold"]),
        "price": first_match(columns, PRICE_CANDIDATES),
        "discount": first_match(columns, DISCOUNT_CANDIDATES),
        "profit": first_match(columns, PROFIT_CANDIDATES),
        "city": first_match(columns, ["city", "city_type", "state"]),
        "region": first_match(columns, ["region", "state", "city_type"]),
    }
    if not detected["date"]:
        raise ValueError("No date column detected.")
    if not detected["quantity"] and not detected["sales"]:
        fallback = first_match(columns, TARGET_CANDIDATES)
        if not fallback:
            raise ValueError("No quantity or sales target column detected.")
        detected["sales"] = fallback

    target_col = detected["quantity"] or detected["sales"]
    target_label = "Units sold" if detected["quantity"] else "Sales amount"
    product_col = detected["product"]
    if product_col and raw[product_col].nunique(dropna=True) / max(1, len(raw)) > 0.05:
        product_col = detected["sub_category"] or detected["category"] or product_col
        warnings.append("Some product-level demand is sparse. RetailIQ applies fallback aggregation to improve forecast stability.")

    date = pd.to_datetime(raw[detected["date"]], errors="coerce")
    sales = pd.to_numeric(raw[detected["sales"]], errors="coerce") if detected["sales"] else pd.to_numeric(raw[target_col], errors="coerce")
    quantity = pd.to_numeric(raw[detected["quantity"]], errors="coerce") if detected["quantity"] else np.nan
    records = pd.DataFrame(
        {
            "date": date,
            "store_key": raw[detected["store"]].astype(str) if detected["store"] else "All Stores",
            "product_key": raw[product_col].astype(str) if product_col else raw[detected["category"]].astype(str) if detected["category"] else "All Products",
            "category": raw[detected["category"]].astype(str) if detected["category"] else "Uncategorized",
            "sales_value": sales,
            "quantity": quantity,
            "price": pd.to_numeric(raw[detected["price"]], errors="coerce") if detected["price"] else np.nan,
            "discount": pd.to_numeric(raw[detected["discount"]], errors="coerce") if detected["discount"] else np.nan,
            "profit": pd.to_numeric(raw[detected["profit"]], errors="coerce") if detected["profit"] else np.nan,
            "city": raw[detected["city"]].astype(str) if detected["city"] else "",
            "region": raw[detected["region"]].astype(str) if detected["region"] else "",
            "raw_source": "demo" if demo else csv_path.name,
        }
    )
    records = records.dropna(subset=["date", "sales_value"])
    if detected["quantity"]:
        records = records.dropna(subset=["quantity"])
    records = records[records["sales_value"] >= 0]
    records["target"] = records["quantity"] if detected["quantity"] else records["sales_value"]
    records = records[records["target"] >= 0].sort_values("date").reset_index(drop=True)
    return ParsedData(raw=raw, records=records, detected_columns=detected, target_column=target_col, target_label=target_label, demo_data=demo, warnings=warnings)
