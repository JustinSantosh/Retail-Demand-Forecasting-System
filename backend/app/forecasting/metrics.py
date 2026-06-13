import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(actual, predicted) -> dict[str, float]:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mask = np.isfinite(actual) & np.isfinite(predicted)
    actual, predicted = actual[mask], predicted[mask]
    if len(actual) == 0:
        return {"mae": 0.0, "rmse": 0.0, "mape": 0.0, "r2": 0.0, "bias": 0.0}
    nz = np.abs(actual) > 1e-8
    mape = float(np.mean(np.abs((actual[nz] - predicted[nz]) / actual[nz])) * 100) if nz.any() else 0.0
    denom = float(np.sum(np.abs(actual)))
    wmape = float(np.sum(np.abs(actual - predicted)) / denom * 100) if denom > 1e-8 else 0.0
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "mape": mape,
        "wmape": wmape,
        "r2": float(r2_score(actual, predicted)) if len(actual) > 1 else 0.0,
        "bias": float(np.mean(predicted - actual)),
    }


def quality_band(wmape: float) -> str:
    if wmape < 30:
        return "Strong"
    if wmape <= 60:
        return "Moderate"
    return "Weak"
