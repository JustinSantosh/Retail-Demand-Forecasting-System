from app.config import DEFAULT_DATA_PATH
from app.forecasting.train import train_pipeline
from app.services.forecast_service import get_forecast
from app.services.inventory_service import recommendation


def main() -> None:
    metrics = train_pipeline(DEFAULT_DATA_PATH)
    print("RetailIQ India model verification")
    print(f"best model: {metrics['best_model']}")
    print(f"forecast quality: {metrics.get('best_model_quality')}")
    print(f"aggregation level: {metrics.get('aggregation_level')} ({metrics.get('aggregation_label')})")
    for name, values in metrics["models"].items():
        print(
            f"{name}: MAE={values['mae']:.3f} RMSE={values['rmse']:.3f} "
            f"MAPE={values['mape']:.2f}% WMAPE={values['wmape']:.2f}% "
            f"R2={values['r2']:.3f} Bias={values['bias']:.3f}"
        )
    sample_forecast = get_forecast(horizon=7)
    print(f"sample forecast total: {sample_forecast['forecast_total']:.2f}")
    sample_inventory = recommendation(None, None, current_stock=300, lead_time=3)
    print(f"sample inventory recommendation: {sample_inventory['explanation']}")


if __name__ == "__main__":
    main()
