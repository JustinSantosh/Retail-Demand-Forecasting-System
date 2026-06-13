from pydantic import BaseModel


class ForecastRequest(BaseModel):
    store: str | None = None
    product: str | None = None
    horizon: int = 30
    model: str = "best"


class InventoryRequest(BaseModel):
    store: str | None = None
    product: str | None = None
    current_stock: float = 100
    lead_time: int = 3
    service_level: str = "balanced"
    safety_multiplier: float | None = None

