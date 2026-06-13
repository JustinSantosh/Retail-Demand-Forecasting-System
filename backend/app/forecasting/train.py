from __future__ import annotations

import argparse
import copy
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.preprocessing import OrdinalEncoder

from app.config import DEFAULT_DATA_PATH, MODEL_DIR
from app.database import connect, init_db
from app.forecasting.features import aggregation_diagnostics, aggregate_daily, choose_aggregation_level, make_supervised
from app.forecasting.metrics import quality_band, regression_metrics
from app.forecasting.parser import load_and_parse

CATEGORICAL = ["store_key", "product_key", "category", "region", "aggregation_level"]
DROP_COLUMNS = ["date", "target", "sales_value", "quantity", "profit"]


def _split_by_date(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    dates = sorted(pd.to_datetime(df["date"]).unique())
    if len(dates) < 10:
        split_date = dates[max(1, int(len(dates) * 0.8) - 1)]
    else:
        split_date = dates[int(len(dates) * 0.8)]
    train = df[pd.to_datetime(df["date"]) < split_date]
    test = df[pd.to_datetime(df["date"]) >= split_date]
    if train.empty or test.empty:
        pivot = max(1, int(len(df) * 0.8))
        train, test = df.iloc[:pivot], df.iloc[pivot:]
    return train, test


def _add_frequency_features(train: pd.DataFrame, test: pd.DataFrame, full: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train = train.copy()
    test = test.copy()
    full = full.copy()
    denom = max(1, len(train))
    for col in CATEGORICAL:
        freq = train[col].astype(str).value_counts().to_dict()
        for frame in [train, test, full]:
            frame[f"{col}_freq"] = frame[col].astype(str).map(freq).fillna(0) / denom
    return train, test, full


def _encode(train: pd.DataFrame, test: pd.DataFrame, full: pd.DataFrame):
    encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    train = train.copy()
    test = test.copy()
    full = full.copy()
    train, test, full = _add_frequency_features(train, test, full)
    encoder.fit(full[CATEGORICAL].astype(str))
    for frame in [train, test, full]:
        frame[CATEGORICAL] = encoder.transform(frame[CATEGORICAL].astype(str))
    feature_columns = [c for c in full.columns if c not in DROP_COLUMNS]
    return train, test, full, encoder, feature_columns


def _predict_model(model, X_test: pd.DataFrame, log_target: bool) -> np.ndarray:
    pred = model.predict(X_test)
    if log_target:
        pred = np.expm1(pred)
    return np.maximum(0, pred)


def _selection_score(values: dict[str, float]) -> float:
    return values["mae"] + (values.get("wmape", 0.0) / 100.0) + abs(values.get("bias", 0.0)) * 0.05


def train_pipeline(data_path: Path = DEFAULT_DATA_PATH) -> dict:
    init_db()
    parsed = load_and_parse(data_path)
    aggregation_level = choose_aggregation_level(parsed.records)
    aggregation_stats = aggregation_diagnostics(parsed.records)
    daily = aggregate_daily(parsed.records, aggregation_level)
    supervised = make_supervised(daily)
    train_df, test_df = _split_by_date(supervised)
    train_df, test_df, full_df, encoder, feature_columns = _encode(train_df, test_df, supervised)
    X_train, y_train = train_df[feature_columns], train_df["target"]
    X_test, y_test = test_df[feature_columns], test_df["target"]

    naive_pred = np.maximum(0, test_df["lag_1"].to_numpy())
    moving_pred = np.maximum(0, test_df["rolling_mean_7"].to_numpy())
    models: dict[str, dict] = {
        "naive_baseline": {"metrics": regression_metrics(y_test, naive_pred), "predictions": naive_pred},
        "moving_average": {"metrics": regression_metrics(y_test, moving_pred), "predictions": moving_pred},
    }
    candidates = {
        "random_forest": RandomForestRegressor(n_estimators=120, max_depth=16, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "extra_trees": ExtraTreesRegressor(n_estimators=160, max_depth=18, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "gradient_boosting": GradientBoostingRegressor(n_estimators=160, max_depth=3, learning_rate=0.05, random_state=42),
        "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=220, learning_rate=0.05, max_leaf_nodes=31, l2_regularization=0.05, random_state=42),
    }
    try:
        from lightgbm import LGBMRegressor

        candidates["lightgbm"] = LGBMRegressor(n_estimators=250, learning_rate=0.05, num_leaves=31, random_state=42, n_jobs=-1, verbose=-1)
    except Exception:
        pass

    for name, model in candidates.items():
        for transform in ["raw", "log1p"]:
            variant_name = name if transform == "raw" else f"{name}_log"
            target = np.log1p(y_train) if transform == "log1p" else y_train
            model_variant = copy.deepcopy(model)
            model_variant.fit(X_train, target)
            pred = _predict_model(model_variant, X_test, transform == "log1p")
            models[variant_name] = {"model": model_variant, "metrics": regression_metrics(y_test, pred), "predictions": pred, "target_transform": transform}
            joblib.dump(model_variant, MODEL_DIR / f"{variant_name}.joblib")

    best_name = min(models, key=lambda name: _selection_score(models[name]["metrics"]))
    best_model = models[best_name].get("model")
    if best_model is not None:
        joblib.dump(best_model, MODEL_DIR / "best_model.joblib")
    joblib.dump(feature_columns, MODEL_DIR / "feature_columns.joblib")
    joblib.dump(encoder, MODEL_DIR / "encoders.joblib")
    artifacts = {"daily": daily, "supervised": supervised, "test": test_df, "actual": y_test.tolist(), "best_predictions": models[best_name]["predictions"].tolist()}
    joblib.dump(artifacts, MODEL_DIR / "pipeline_artifacts.joblib")

    sparse_combinations = int(sum(1 for v in aggregation_stats.values() if v["density"] < 0.35 or v["near_zero_pct"] >= 45))
    target_series = parsed.records["target"]
    metrics = {
        "trained_at": datetime.now(UTC).isoformat(),
        "target_column": parsed.target_column,
        "target_label": parsed.target_label,
        "aggregation_level": aggregation_level,
        "aggregation_label": aggregation_stats[aggregation_level]["label"],
        "aggregation_diagnostics": aggregation_stats,
        "sparse_aggregation_levels": sparse_combinations,
        "rows_loaded": int(len(parsed.raw)),
        "rows_after_cleaning": int(len(parsed.records)),
        "rows_used": int(len(supervised)),
        "feature_count": len(feature_columns),
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "train_start": str(pd.to_datetime(train_df["date"]).min().date()) if not train_df.empty else None,
        "train_end": str(pd.to_datetime(train_df["date"]).max().date()) if not train_df.empty else None,
        "test_start": str(pd.to_datetime(test_df["date"]).min().date()) if not test_df.empty else None,
        "test_end": str(pd.to_datetime(test_df["date"]).max().date()) if not test_df.empty else None,
        "detected_columns": parsed.detected_columns,
        "demo_data": parsed.demo_data,
        "warnings": parsed.warnings or [],
        "best_model": best_name,
        "best_model_quality": quality_band(models[best_name]["metrics"]["wmape"]),
        "models": {name: value["metrics"] for name, value in models.items()},
        "target_distribution": {
            "min": float(target_series.min()),
            "max": float(target_series.max()),
            "mean": float(target_series.mean()),
            "median": float(target_series.median()),
            "zero_or_near_zero_pct": float((target_series <= 1).mean() * 100),
        },
    }
    with open(MODEL_DIR / "metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    with connect() as conn:
        conn.execute("DELETE FROM sales_records")
        parsed.records.drop(columns=["target"]).to_sql("sales_records", conn, if_exists="append", index=False)
        conn.execute(
            """
            INSERT INTO forecast_runs
            (model_name, target_column, aggregation_level, train_start, train_end, test_start, test_end, mae, rmse, mape, r2, bias, rows_used, feature_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                best_name,
                parsed.target_column,
                aggregation_level,
                metrics["train_start"],
                metrics["train_end"],
                metrics["test_start"],
                metrics["test_end"],
                metrics["models"][best_name]["mae"],
                metrics["models"][best_name]["rmse"],
                metrics["models"][best_name]["mape"],
                metrics["models"][best_name]["r2"],
                metrics["models"][best_name]["bias"],
                metrics["rows_used"],
                metrics["feature_count"],
            ),
        )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(DEFAULT_DATA_PATH))
    args = parser.parse_args()
    summary = train_pipeline(Path(args.data))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
