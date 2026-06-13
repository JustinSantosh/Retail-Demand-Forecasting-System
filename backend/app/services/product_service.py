import pandas as pd

from app.services.data_service import load_records


def explore(product: str | None = None, store: str | None = None) -> dict:
    records, _ = load_records()
    records["date"] = pd.to_datetime(records["date"])
    if product:
        records = records[records["product_key"].astype(str) == str(product)]
    if store:
        records = records[records["store_key"].astype(str) == str(store)]
    if records.empty:
        records, _ = load_records()
        records["date"] = pd.to_datetime(records["date"])
    daily = records.groupby("date", as_index=False).agg(target=("target", "sum"))
    avg = float(daily["target"].mean()) if not daily.empty else 0.0
    volatility = float(daily["target"].std()) if len(daily) > 1 else 0.0
    recent = float(daily.tail(14)["target"].mean()) if not daily.empty else 0.0
    prior = float(daily.head(14)["target"].mean()) if len(daily) >= 14 else avg
    trend = "Rising" if recent > prior * 1.05 else "Falling" if recent < prior * 0.95 else "Stable"
    classification = "Fast-moving" if avg >= daily["target"].quantile(0.75) else "Slow-moving" if avg <= daily["target"].quantile(0.25) else "Stable"
    action = "Increase stock" if trend == "Rising" or classification == "Fast-moving" else "Reduce reorder" if trend == "Falling" else "Maintain stock"
    return {
        "product": product or "All Products",
        "store": store or "All Stores",
        "historical_demand": daily.assign(date=daily["date"].dt.strftime("%Y-%m-%d")).tail(120).to_dict("records"),
        "average_sales": avg,
        "volatility": volatility,
        "recent_trend": trend,
        "demand_classification": classification,
        "suggested_action": action,
    }

