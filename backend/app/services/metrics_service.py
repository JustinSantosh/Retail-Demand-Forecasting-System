from app.services.data_service import load_metrics


def model_metrics() -> dict:
    metrics = load_metrics()
    return {
        "dataset_summary": {
            "rows_loaded": metrics.get("rows_loaded"),
            "rows_after_cleaning": metrics.get("rows_after_cleaning"),
            "rows_used": metrics.get("rows_used"),
            "demo_data": metrics.get("demo_data", False),
            "target_distribution": metrics.get("target_distribution", {}),
        },
        "target_column": metrics.get("target_column"),
        "target_label": metrics.get("target_label"),
        "aggregation_level": metrics.get("aggregation_level"),
        "aggregation_label": metrics.get("aggregation_label"),
        "aggregation_diagnostics": metrics.get("aggregation_diagnostics", {}),
        "train_date_range": [metrics.get("train_start"), metrics.get("train_end")],
        "test_date_range": [metrics.get("test_start"), metrics.get("test_end")],
        "feature_count": metrics.get("feature_count"),
        "last_trained_timestamp": metrics.get("trained_at"),
        "best_model": metrics.get("best_model"),
        "best_model_quality": metrics.get("best_model_quality"),
        "model_comparison": [{"model": name, **values} for name, values in metrics.get("models", {}).items()],
        "metric_explanations": {
            "mae": "Average units off per forecast.",
            "rmse": "Penalizes larger forecast misses.",
            "mape": "Percentage error; may be unstable for low-volume products.",
            "wmape": "Business-friendly weighted percentage error. Preferred for sparse retail demand.",
            "r2": "Variance explained on the time-based test period.",
            "bias": "Negative means slight underforecasting; positive means overforecasting.",
        },
        "warnings": metrics.get("warnings", []),
    }
