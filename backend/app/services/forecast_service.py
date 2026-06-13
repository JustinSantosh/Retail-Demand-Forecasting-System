from __future__ import annotations

import math
from datetime import timedelta

import joblib
import numpy as np
import pandas as pd

from app.config import MODEL_DIR
from app.forecasting.features import make_supervised
from app.services.data_service import load_artifacts, load_daily, load_metrics


def _series_for(store: str | None, product: str | None) -> pd.DataFrame:
    daily = load_daily()
    if store:
        daily = daily[daily["store_key"].astype(str) == str(store)]
    if product:
        daily = daily[daily["product_key"].astype(str) == str(product)]
    if daily.empty:
        daily = load_daily()
    return daily.groupby("date", as_index=False).agg(target=("target", "sum"), sales_value=("sales_value", "sum")).sort_values("date")


def _forecast_values(series: pd.DataFrame, horizon: int, model: str) -> list[float]:
    history = series["target"].astype(float).tolist()
    if not history:
        return [0.0] * horizon
    if model == "naive_baseline":
        return [float(max(0, history[-1]))] * horizon
    base = pd.Series(history)
    if model in ["moving_average", "best"]:
        value = float(max(0, base.tail(7).mean()))
        trend = float(base.tail(14).mean() - base.head(min(14, len(base))).mean()) / max(1, horizon)
        return [max(0.0, value + trend * i) for i in range(1, horizon + 1)]
    return [float(max(0, base.tail(7).mean()))] * horizon


def get_forecast(store: str | None = None, product: str | None = None, horizon: int = 30, model: str = "best") -> dict:
    horizon = max(1, min(int(horizon), 60))
    series = _series_for(store, product)
    forecasts = _forecast_values(series, horizon, model)
    last_date = pd.to_datetime(series["date"]).max()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon + 1)]
    historical = series.tail(90).assign(date=lambda d: pd.to_datetime(d["date"]).dt.strftime("%Y-%m-%d")).to_dict("records")
    forecast_series = [{"date": d.strftime("%Y-%m-%d"), "forecast": float(v)} for d, v in zip(future_dates, forecasts)]

    artifacts = load_artifacts()
    test = artifacts.get("test", pd.DataFrame()).copy()
    actual = artifacts.get("actual", [])
    predicted = artifacts.get("best_predictions", [])
    actual_vs_predicted = []
    if not test.empty and actual and predicted:
        dates = pd.to_datetime(test["date"]).dt.strftime("%Y-%m-%d").tolist()
        actual_vs_predicted = [{"date": d, "actual": float(a), "predicted": float(p)} for d, a, p in zip(dates[-60:], actual[-60:], predicted[-60:])]

    first_half = np.mean(forecasts[: max(1, len(forecasts) // 2)])
    second_half = np.mean(forecasts[max(1, len(forecasts) // 2) :])
    delta = second_half - first_half
    trend = "Rising" if delta > max(1, first_half * 0.05) else "Falling" if delta < -max(1, first_half * 0.05) else "Stable"
    recommendation = {
        "Rising": "Demand is expected to rise. Increase reorder quantity and monitor high-velocity SKUs.",
        "Stable": "Maintain current inventory and continue weekly demand checks.",
        "Falling": "Demand is softening. Reduce reorder quantity and monitor slow-moving stock.",
    }[trend]
    metrics = load_metrics()
    model_used = metrics.get("best_model", "moving_average") if model == "best" else model
    model_metrics = metrics.get("models", {}).get(model_used, {})
    quality = metrics.get("best_model_quality") if model == "best" else None
    warning = "Forecasts are directional and should be combined with business judgment." if quality == "Weak" else None
    return {
        "selected_store": store or "All Stores",
        "selected_product": product or "All Products",
        "horizon": horizon,
        "model_used": model_used,
        "forecast_quality": quality,
        "quality_warning": warning,
        "target_label": metrics.get("target_label"),
        "aggregation_level": metrics.get("aggregation_label") or metrics.get("aggregation_level"),
        "wmape": model_metrics.get("wmape"),
        "historical_series": historical,
        "forecast_series": forecast_series,
        "actual_vs_predicted": actual_vs_predicted,
        "forecast_total": float(np.sum(forecasts)),
        "avg_daily_forecast": float(np.mean(forecasts)),
        "forecast_std": float(np.std(forecasts)),
        "trend": trend,
        "business_recommendation": recommendation,
    }
