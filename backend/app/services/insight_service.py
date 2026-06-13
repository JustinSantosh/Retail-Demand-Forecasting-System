import pandas as pd

from app.services.data_service import load_records


def insights() -> dict:
    records, _ = load_records()
    records["date"] = pd.to_datetime(records["date"])
    by_store = records.groupby("store_key", as_index=False).agg(target=("target", "sum")).sort_values("target", ascending=False)
    by_category = records.groupby("category", as_index=False).agg(target=("target", "sum")).sort_values("target", ascending=False)
    weekday = records.assign(is_weekend=records["date"].dt.dayofweek >= 5).groupby("is_weekend", as_index=False).agg(target=("target", "mean"))
    weekend_value = float(weekday[weekday["is_weekend"]]["target"].mean()) if True in weekday["is_weekend"].values else 0.0
    weekday_value = float(weekday[~weekday["is_weekend"]]["target"].mean()) if False in weekday["is_weekend"].values else 0.0
    uplift = ((weekend_value - weekday_value) / weekday_value * 100) if weekday_value else 0.0
    monthly = records.groupby(records["date"].dt.month, as_index=False).agg(target=("target", "sum"))
    discount_impact = None
    if records["discount"].notna().any():
        discount_impact = records.assign(discounted=records["discount"].fillna(0) > 0).groupby("discounted", as_index=False).agg(avg_demand=("target", "mean"), avg_profit=("profit", "mean")).to_dict("records")
    weekend_note = (
        "Weekend demand is nearly stable compared with weekday demand, indicating limited weekend uplift in this dataset."
        if abs(uplift) < 2
        else f"Weekend demand is {abs(uplift):.1f}% {'higher' if uplift > 0 else 'lower'} than weekday demand."
    )
    return {
        "top_stores": by_store.head(8).to_dict("records"),
        "low_stores": by_store.tail(8).to_dict("records"),
        "top_categories": by_category.head(8).to_dict("records"),
        "slow_categories": by_category.tail(8).to_dict("records"),
        "weekend_vs_weekday": {"weekday_avg": weekday_value, "weekend_avg": weekend_value, "weekend_uplift_pct": uplift},
        "monthly_pattern": monthly.to_dict("records"),
        "discount_impact": discount_impact,
        "profit_insights": {
            "total_profit": float(records["profit"].fillna(0).sum()),
            "avg_margin_proxy": float((records["profit"].fillna(0).sum() / records["sales_value"].sum()) * 100) if records["sales_value"].sum() else 0,
        },
        "insight_examples": [
            weekend_note,
            f"{by_category.iloc[0]['category']} is the strongest category by demand." if not by_category.empty else "Category data is unavailable.",
            "Festival and salary-week flags are approximate and should be refined before production use.",
            "Profit margin proxy is estimated from available dataset fields and should be treated as directional.",
        ],
    }
