from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "app" / "models"
DB_PATH = BASE_DIR / "retailiq.sqlite"
DEFAULT_DATA_PATH = DATA_DIR / "indian_store_data.csv"

DATA_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

