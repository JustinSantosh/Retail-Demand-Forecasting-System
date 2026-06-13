import pandas as pd

from app.utils.indian_calendar import add_india_seasonality


AGGREGATION_LEVELS = {
    "category_daily": {
        "label": "category daily demand",
        "keys": ["category"],
        "candidates": ["date + category"],
    },
    "store_category_daily": {
        "label": "store-category daily demand",
        "keys": ["store_key", "category"],
        "candidates": ["date + store + category"],
    },
    "region_category_daily": {
        "label": "region-category daily demand",
        "keys": ["region", "category"],
        "candidates": ["date + region + category"],
    },
    "product_daily": {
        "label": "product daily demand",
        "keys": ["product_key"],
        "candidates": ["date + product"],
    },
    "store_product_daily": {
        "label": "store-product daily demand",
        "keys": ["store_key", "product_key"],
        "candidates": ["date + store + product"],
    },
}


def aggregation_diagnostics(records: pd.DataFrame) -> dict:
    diagnostics = {}
    total_days = max(1, pd.to_datetime(records["date"]).nunique())
    for level, config in AGGREGATION_LEVELS.items():
        keys = config["keys"]
        combo_count = max(1, records[keys].drop_duplicates().shape[0])
        daily = records.groupby(["date", *keys], as_index=False).agg(target=("target", "sum"))
        possible_rows = total_days * combo_count
        density = len(daily) / possible_rows if possible_rows else 0
        near_zero_pct = float((daily["target"] <= 1).mean() * 100) if not daily.empty else 0.0
        diagnostics[level] = {
            "label": config["label"],
            "keys": keys,
            "rows": int(len(daily)),
            "combinations": int(combo_count),
            "density": float(density),
            "near_zero_pct": near_zero_pct,
            "median_target": float(daily["target"].median()) if not daily.empty else 0.0,
        }
    return diagnostics


def choose_aggregation_level(records: pd.DataFrame) -> str:
    diagnostics = aggregation_diagnostics(records)
    preferred = ["store_product_daily", "store_category_daily", "region_category_daily", "product_daily", "category_daily"]
    for level in preferred:
        item = diagnostics[level]
        if item["density"] >= 0.35 and item["near_zero_pct"] < 45 and item["median_target"] >= 2:
            return level
    return "store_category_daily"


def aggregate_daily(records: pd.DataFrame, level: str | None = None) -> pd.DataFrame:
    selected = level or choose_aggregation_level(records)
    config = AGGREGATION_LEVELS[selected]
    keys = config["keys"]
    grouped = (
        records.groupby(["date", *keys], as_index=False)
        .agg(target=("target", "sum"), sales_value=("sales_value", "sum"), quantity=("quantity", "sum"), discount=("discount", "mean"), profit=("profit", "sum"))
        .sort_values([*keys, "date"])
    )
    for key in ["store_key", "product_key", "category", "region"]:
        if key not in grouped.columns:
            grouped[key] = "All"
    grouped["aggregation_level"] = selected
    return grouped


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    out["day_of_week"] = out["date"].dt.dayofweek
    out["week_of_year"] = out["date"].dt.isocalendar().week.astype(int)
    out["month"] = out["date"].dt.month
    out["quarter"] = out["date"].dt.quarter
    out["year"] = out["date"].dt.year
    out["is_weekend"] = out["day_of_week"].isin([5, 6]).astype(int)
    out["is_month_start"] = out["date"].dt.is_month_start.astype(int)
    out["is_month_end"] = out["date"].dt.is_month_end.astype(int)
    return add_india_seasonality(out)


def make_supervised(daily: pd.DataFrame) -> pd.DataFrame:
    out = add_time_features(daily)
    group_keys = ["store_key", "product_key", "category", "region"]
    group = out.groupby(group_keys)["target"]
    for lag in [1, 2, 3, 7, 14, 21, 28, 56]:
        out[f"lag_{lag}"] = group.shift(lag)
    for window in [3, 7, 14, 28]:
        shifted = group.shift(1)
        out[f"rolling_mean_{window}"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(window, min_periods=1).mean())
    shifted = group.shift(1)
    out["rolling_median_7"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(7, min_periods=1).median())
    out["rolling_max_7"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(7, min_periods=1).max())
    out["rolling_min_7"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(7, min_periods=1).min())
    shifted = group.shift(1)
    out["rolling_std_7"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(7, min_periods=2).std())
    out["rolling_std_14"] = shifted.groupby([out[k] for k in group_keys]).transform(lambda s: s.rolling(14, min_periods=2).std())
    out["diff_1"] = group.shift(1) - group.shift(2)
    out["diff_7"] = group.shift(1) - group.shift(8)
    out["rolling_growth_7"] = (
        out.groupby(group_keys)["rolling_mean_7"]
        .pct_change(fill_method=None)
        .replace([float("inf"), -float("inf")], 0)
    )
    out["rolling_growth_14"] = (
        out.groupby(group_keys)["rolling_mean_14"]
        .pct_change(fill_method=None)
        .replace([float("inf"), -float("inf")], 0)
    )
    expanding = shifted.groupby([out["store_key"], out["product_key"]])
    out["group_mean_sales"] = expanding.transform(lambda s: s.expanding(min_periods=1).mean())
    out["group_median_sales"] = expanding.transform(lambda s: s.expanding(min_periods=1).median())
    out["group_std_sales"] = expanding.transform(lambda s: s.expanding(min_periods=2).std())
    out["group_last_7_mean"] = out["rolling_mean_7"]
    out["group_last_28_mean"] = out["rolling_mean_28"]
    out["store_mean_sales"] = group.shift(1).groupby(out["store_key"]).transform(lambda s: s.expanding(min_periods=1).mean())
    out["category_mean_sales"] = group.shift(1).groupby(out["category"]).transform(lambda s: s.expanding(min_periods=1).mean())
    out["product_mean_sales"] = group.shift(1).groupby(out["product_key"]).transform(lambda s: s.expanding(min_periods=1).mean())
    out["discount"] = out["discount"].fillna(0)
    out["discount_flag"] = (out["discount"] > 0).astype(int)
    out["high_discount_flag"] = (out["discount"] >= 0.15).astype(int)
    return out.fillna(0)
