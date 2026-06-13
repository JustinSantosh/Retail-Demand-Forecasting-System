from pathlib import Path

from fastapi import APIRouter, File, UploadFile

from app.config import DEFAULT_DATA_PATH
from app.forecasting.train import train_pipeline
from app.services import data_service, forecast_service, insight_service, inventory_service, metrics_service, product_service
from app.api.schemas import ForecastRequest, InventoryRequest

router = APIRouter()


@router.get("/dashboard")
def dashboard():
    return data_service.dashboard()


@router.get("/filters")
def filters():
    return data_service.filters()


@router.get("/stores")
def stores():
    return data_service.filters()["stores"]


@router.get("/products")
def products():
    return data_service.filters()["products"]


@router.get("/forecast")
def forecast(store: str | None = None, product: str | None = None, horizon: int = 30, model: str = "best"):
    return forecast_service.get_forecast(store, product, horizon, model)


@router.post("/forecast")
def forecast_post(payload: ForecastRequest):
    return forecast_service.get_forecast(payload.store, payload.product, payload.horizon, payload.model)


@router.get("/inventory/recommendation")
def inventory_get(store: str | None = None, product: str | None = None, current_stock: float = 100, lead_time: int = 3, service_level: str = "balanced"):
    return inventory_service.recommendation(store, product, current_stock, lead_time, service_level)


@router.post("/inventory/recommendation")
def inventory_post(payload: InventoryRequest):
    return inventory_service.recommendation(payload.store, payload.product, payload.current_stock, payload.lead_time, payload.service_level, payload.safety_multiplier)


@router.get("/insights")
def insights():
    return insight_service.insights()


@router.get("/product-explorer")
def product_explorer(product: str | None = None, store: str | None = None):
    return product_service.explore(product, store)


@router.get("/model-metrics")
def model_metrics():
    return metrics_service.model_metrics()


@router.post("/upload-dataset")
async def upload_dataset(file: UploadFile = File(...)):
    content = await file.read()
    DEFAULT_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DEFAULT_DATA_PATH.write_bytes(content)
    summary = train_pipeline(DEFAULT_DATA_PATH)
    return {"filename": file.filename, **summary}


@router.post("/retrain")
def retrain():
    return train_pipeline(DEFAULT_DATA_PATH)

