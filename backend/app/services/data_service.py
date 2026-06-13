from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from app.config import DEFAULT_DATA_PATH, MODEL_DIR
from app.forecasting.features import aggregate_daily
from app.forecasting.parser import load_and_parse


def metrics_path() -> Path:
    return MODEL_DIR / "metrics.json"


def load_metrics() -> dict:
    if metrics_path().exists():
        return json.loads(metrics_path().read_text(encoding="utf-8"))
    return {}


def _data_signature() -> tuple[str, float]:
    if DEFAULT_DATA_PATH.exists():
        return (str(DEFAULT_DATA_PATH), DEFAULT_DATA_PATH.stat().st_mtime)
    return (str(DEFAULT_DATA_PATH), 0.0)


@lru_cache(maxsize=4)
def _load_records_cached(path: str, mtime: float) -> tuple[pd.DataFrame, dict]:
    parsed = load_and_parse(DEFAULT_DATA_PATH)
    return parsed.records, {
        "detected_columns": parsed.detected_columns,
        "target_column": parsed.target_column,
        "target_label": parsed.target_label,
        "demo_data": parsed.demo_data,
        "warnings": parsed.warnings or [],
    }


def load_records() -> tuple[pd.DataFrame, dict]:
    path, mtime = _data_signature()
    records, meta = _load_records_cached(path, mtime)
    return records.copy(), dict(meta)


@lru_cache(maxsize=4)
def _load_daily_cached(path: str, mtime: float) -> pd.DataFrame:
    records, _ = _load_records_cached(path, mtime)
    return aggregate_daily(records)


def load_daily() -> pd.DataFrame:
    path, mtime = _data_signature()
    return _load_daily_cached(path, mtime).copy()


def load_artifacts() -> dict:
    path = MODEL_DIR / "pipeline_artifacts.joblib"
    if path.exists():
        return joblib.load(path)
    daily = load_daily()
    return {"daily": daily, "supervised": daily, "test": daily.tail(30), "actual": [], "best_predictions": []}


def dashboard() -> dict:
    records, meta = load_records()
    metrics = load_metrics()
    records["date"] = pd.to_datetime(records["date"])
    daily = records.groupby("date", as_index=False).agg(target=("target", "sum"), sales_value=("sales_value", "sum"))
    monthly = records.groupby(records["date"].dt.to_period("M")).agg(target=("target", "sum")).reset_index()
    monthly["date"] = monthly["date"].astype(str)
    weekday = records.assign(weekday=records["date"].dt.day_name()).groupby("weekday", as_index=False).agg(target=("target", "sum"))
    by_category = records.groupby("category", as_index=False).agg(target=("target", "sum"), sales_value=("sales_value", "sum")).sort_values("target", ascending=False).head(10)
    by_store = records.groupby("store_key", as_index=False).agg(target=("target", "sum"), sales_value=("sales_value", "sum")).sort_values("target", ascending=False).head(10)
    top_products = records.groupby("product_key", as_index=False).agg(target=("target", "sum")).sort_values("target", ascending=False).head(10)
    discount = records.dropna(subset=["discount"]).groupby(pd.cut(records["discount"].fillna(0), bins=[-0.01, 0, 0.1, 0.2, 1], labels=["None", "Low", "Medium", "High"]), observed=False).agg(target=("target", "sum")).reset_index()
    return {
        "hero": "Forecast demand. Reduce stockouts. Plan inventory smarter.",
        "forecast_target": f"Forecast target: {meta['target_label']}",
        "aggregation_level": metrics.get("aggregation_label") or metrics.get("aggregation_level"),
        "total_sales": float(records["sales_value"].sum()),
        "total_demand": float(records["target"].sum()),
        "total_transactions": int(len(records)),
        "stores_count": int(records["store_key"].nunique()),
        "products_count": int(records["product_key"].nunique()),
        "categories_count": int(records["category"].nunique()),
        "date_range": [str(records["date"].min().date()), str(records["date"].max().date())],
        "avg_daily_sales": float(daily["sales_value"].mean()),
        "top_category": by_category.iloc[0]["category"] if not by_category.empty else None,
        "top_store": by_store.iloc[0]["store_key"] if not by_store.empty else None,
        "model_status": "trained" if metrics else "not trained",
        "forecast_quality": metrics.get("best_model_quality"),
        "best_model": metrics.get("best_model"),
        "target_label": metrics.get("target_label") or meta["target_label"],
        "rows_used": metrics.get("rows_used"),
        "feature_count": metrics.get("feature_count"),
        "last_trained_timestamp": metrics.get("trained_at"),
        "demo_data": meta["demo_data"],
        "warnings": meta["warnings"],
        "charts": {
            "sales_trend": daily.assign(date=daily["date"].dt.strftime("%Y-%m-%d")).to_dict("records"),
            "monthly_trend": monthly.to_dict("records"),
            "weekday_pattern": weekday.to_dict("records"),
            "category_sales": by_category.to_dict("records"),
            "store_sales": by_store.to_dict("records"),
            "top_products": top_products.to_dict("records"),
            "discount_impact": discount.astype({"discount": str}).to_dict("records"),
        },
    }


def filters() -> dict:
    records, _ = load_records()
    return {
        "stores": sorted(records["store_key"].dropna().astype(str).unique().tolist())[:200],
        "products": sorted(records["product_key"].dropna().astype(str).unique().tolist())[:500],
        "categories": sorted(records["category"].dropna().astype(str).unique().tolist()),
        "regions": sorted(records["region"].dropna().astype(str).unique().tolist()),
        "available_models": ["best", "naive_baseline", "moving_average", "random_forest", "gradient_boosting"],
        "horizon_options": [7, 14, 30],
    }
