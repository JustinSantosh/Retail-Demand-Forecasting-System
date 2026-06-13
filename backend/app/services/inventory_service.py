from __future__ import annotations

from app.services.forecast_service import get_forecast


MULTIPLIERS = {"aggressive": 0.75, "balanced": 1.0, "conservative": 1.35}


def recommendation(store: str | None, product: str | None, current_stock: float, lead_time: int, service_level: str = "balanced", safety_multiplier: float | None = None) -> dict:
    lead_time = max(1, min(int(lead_time), 30))
    forecast = get_forecast(store, product, horizon=max(7, lead_time), model="best")
    multiplier = float(safety_multiplier if safety_multiplier is not None else MULTIPLIERS.get(service_level, 1.0))
    forecast_demand = forecast["avg_daily_forecast"] * lead_time
    safety_stock = forecast["forecast_std"] * multiplier
    reorder_point = forecast_demand + safety_stock
    reorder_quantity = max(0.0, reorder_point - float(current_stock))
    stockout_risk = "High" if current_stock < forecast_demand else "Medium" if current_stock < reorder_point else "Low"
    overstock_risk = "High" if current_stock > reorder_point * 1.8 else "Medium" if current_stock > reorder_point * 1.25 else "Low"
    return {
        "forecast_demand": float(forecast_demand),
        "current_stock": float(current_stock),
        "lead_time_days": lead_time,
        "safety_stock": float(safety_stock),
        "reorder_point": float(reorder_point),
        "reorder_quantity": float(reorder_quantity),
        "stockout_risk": stockout_risk,
        "overstock_risk": overstock_risk,
        "explanation": f"Forecasted {lead_time}-day demand is {forecast_demand:.0f}. With current stock of {current_stock:.0f}, RetailIQ recommends reordering {reorder_quantity:.0f}. Stockout risk is {stockout_risk}.",
    }

