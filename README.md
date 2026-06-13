# RetailIQ India

Grocery Demand & Inventory Intelligence for India-inspired retail forecasting.

RetailIQ India is a full-stack retail analytics platform that forecasts store/product demand, translates forecasts into inventory recommendations, and explains model quality through a business-friendly dashboard.

This project uses public Kaggle retail data and is inspired by Indian supermarket/retail operations. It does not use any private D-Mart data.

## Product Screenshots

### Demand Forecast

![Demand Forecast - Stable demand](docs/screenshots/demand-forecast-stable.png)

![Demand Forecast - Rising demand](docs/screenshots/demand-forecast-rising.png)

### Inventory Planner

![Inventory Planner](docs/screenshots/inventory-planner.png)

### Store Insights

![Store Insights](docs/screenshots/store-insights.png)

### Product Explorer

![Product Explorer](docs/screenshots/product-explorer.png)

### Model Metrics

![Model Metrics Summary](docs/screenshots/model-metrics-summary.png)

![Model Comparison Table](docs/screenshots/model-comparison.png)

## Problem Statement

Indian retailers need practical ways to estimate near-term demand, reduce stockout risk, avoid over-ordering, and compare store/category performance. RetailIQ India turns historical retail transactions into daily forecasts and inventory planning signals.

## Dataset

- Dataset: Indian Store Data from Kaggle by Abuhumza Khan
- Expected location: `backend/data/indian_store_data.csv`
- Included parser behavior: flexible column detection for date, store/location, product/category, sales, quantity, price, discount, and profit columns
- Target selection: forecasts `Quantity` when available, otherwise forecasts sales/revenue amount
- Fallback: if the CSV is missing, the backend generates a small Indian-style demo dataset and returns a warning

## Tech Stack

- Frontend: React, TypeScript, Vite, Recharts, Lucide React, Tailwind CSS
- Backend: FastAPI, Python, SQLite, Pandas, NumPy, scikit-learn, Pydantic, Joblib
- ML: time-series feature engineering, baseline models, Random Forest, Extra Trees, Gradient Boosting, HistGradientBoosting, time-based evaluation

## Architecture

```text
frontend/ React + TypeScript dashboard
  -> API client
  -> FastAPI backend
  -> parser + feature pipeline + model training
  -> SQLite tables + joblib model artifacts
  -> Kaggle CSV in backend/data/
```

## Data Pipeline

1. Load `backend/data/indian_store_data.csv`.
2. Normalize and auto-detect columns.
3. Parse dates and numeric fields.
4. Choose target: quantity first, sales amount otherwise.
5. Clean invalid rows.
6. Select a stable daily aggregation level from category, store-category, region-category, product, and store-product demand.
7. Create calendar, India-specific seasonality, lag, rolling, group history, trend, discount, and encoded categorical features.
8. Split by time, train raw-target and log-target model variants, evaluate on latest dates.
9. Save metrics and artifacts in `backend/app/models/`.
10. Serve dashboard, forecasts, inventory recommendations, insights, and metrics via FastAPI.

## Feature Engineering

- Calendar: day of week, week of year, month, quarter, year, weekend, month start/end
- India retail flags: Diwali, Holi, Eid, Navratri, Christmas/New Year, festival month, salary week, summer, monsoon, winter
- Lag features: 1, 2, 3, 7, 14, 21, 28, and 56 day lag demand
- Rolling features: 3, 7, 14, and 28 day rolling means; 7 day median/max/min; 7 and 14 day rolling standard deviation
- Group history: group mean/median/std, last 7/28 day mean, store mean, category mean, and product mean
- Trend: 1-day and 7-day differences, 7-day and 14-day rolling growth
- Discount: discount level, discount flag, high discount flag
- Categorical: ordinal encoding plus frequency encoding for store, product, category, region, and aggregation level

## Aggregation Strategy

Retail demand can be sparse when each product/store/day is modeled separately. RetailIQ evaluates category, store-category, region-category, product, and store-product daily demand. It selects the most detailed level that still has acceptable row density, near-zero demand rate, and median demand.

For the included dataset, raw product IDs are too sparse, so the parser forecasts at a reusable product/category level and selects store-product daily demand.

## Models

- Naive baseline
- Moving average baseline
- RandomForestRegressor
- ExtraTreesRegressor
- GradientBoostingRegressor
- HistGradientBoostingRegressor
- LightGBM if already installed, skipped gracefully otherwise
- Raw target and `log1p(target)` variants
- Best model selected using MAE, WMAPE, RMSE, non-negative predictions, and stable bias

Metrics:

- MAE: average absolute forecast error
- RMSE: penalizes large errors
- MAPE: percentage error with zero-actual rows skipped; it can still be inflated when actual demand is very small
- WMAPE: weighted percentage error, preferred for retail demand because it weights error by total actual demand
- R2: explained variance on the test period
- Bias: average overforecasting or underforecasting

Forecast quality bands:

- Good: WMAPE below 30%
- Moderate: WMAPE from 30% to 60%
- Weak: WMAPE above 60%

If quality is weak, the UI warns that forecasts are directional and should be combined with business judgment.

## Current Model Performance

- Best model: Extra Trees Regressor
- Aggregation: store-product daily
- Rows used: 70,076
- Features: 60
- MAE: 3.40
- RMSE: 4.42
- MAPE: 89.77%
- WMAPE: 43.05%
- R2: 0.263
- Bias: -0.07

The model outperforms naive and moving-average baselines, showing that engineered lag, rolling, calendar, and retail seasonality features improve forecast quality.

Baseline improvement summary:

- 38.18% MAE improvement over naive baseline
- 19.24% MAE improvement over moving average baseline
- 39.12% RMSE improvement over naive baseline
- 19.49% RMSE improvement over moving average baseline

WMAPE is used as the preferred business metric because retail demand contains low-volume observations where standard MAPE can become unstable.

## Inventory Logic

```text
forecast_demand_during_lead_time = average_daily_forecast * lead_time_days
safety_stock = forecast_std * safety_multiplier
reorder_point = forecast_demand_during_lead_time + safety_stock
reorder_quantity = max(0, reorder_point - current_stock)
```

Stockout and overstock risk are rule-based so the recommendation remains explainable in interviews and demos.

## API Endpoints

- `GET /health`
- `GET /api/dashboard`
- `GET /api/filters`
- `GET /api/stores`
- `GET /api/products`
- `GET /api/forecast?store={store}&product={product}&horizon=30&model=best`
- `POST /api/forecast`
- `GET /api/inventory/recommendation?store={store}&product={product}&current_stock=100&lead_time=3&service_level=balanced`
- `POST /api/inventory/recommendation`
- `GET /api/insights`
- `GET /api/product-explorer`
- `GET /api/model-metrics`
- `POST /api/upload-dataset`
- `POST /api/retrain`

## Frontend Pages

- Dashboard
- Demand Forecast
- Inventory Planner
- Store Insights
- Product Explorer
- Model Metrics
- Upload Dataset

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

```bash
cd frontend
npm install
```

## Dataset Placement

Place the Kaggle CSV here:

```text
backend/data/indian_store_data.csv
```

If the file is missing, the API starts with demo data and clearly reports that demo data is being used.

## Training

```bash
cd backend
python -m app.forecasting.train --data data/indian_store_data.csv
```

## Run

Backend:

```bash
cd backend
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm run dev
```

## Verification

```bash
cd backend
python -m app.forecasting.verify_dataset
python -m app.forecasting.verify_model_quality
python -m app.forecasting.verify_api
```

```bash
cd frontend
npm run build
```

## Limitations

- Dataset is public/synthetic, not internal retail data
- Festival flags are approximate
- Forecasts depend on source data quality
- MAPE can look inflated when actual daily demand is close to zero; WMAPE is more useful for this retail MVP
- Store-product daily forecasting is sparse and noisy. Aggregating to store-category or category-daily level may improve stability but reduce product-level granularity
- Inventory recommendations are simplified
- Real systems need live stock, supplier lead time, promotions, stockout logs, and price elasticity
- SQLite is used for a local MVP
- No deployment is included yet

## Future Improvements

- LightGBM/XGBoost
- Prophet/ARIMA comparison
- Hierarchical forecasting
- Real Indian holiday calendar integration
- Promotion forecasting
- Price elasticity modeling
- Stockout-aware demand correction
- Store clustering
- Supplier lead-time modeling
- PostgreSQL and deployment
- Model monitoring

## Resume Bullets

1. Built RetailIQ India, a full-stack retail demand forecasting platform using FastAPI, React, SQLite, and scikit-learn to forecast store-product demand from Indian retail sales data.
2. Engineered 60 time-series and retail features including lag demand, rolling statistics, calendar signals, and India-specific seasonality flags, improving forecast accuracy over naive and moving-average baselines.
3. Integrated forecasting with inventory planning logic to estimate reorder quantity, safety stock, stockout risk, and overstock risk through an interactive business dashboard.

## Interview Explanation

30-second explanation:

RetailIQ India is a full-stack retail demand forecasting and inventory intelligence platform built using Indian retail sales data. It forecasts future units sold using time-series features such as lag demand, rolling averages, calendar signals, and India-specific seasonality flags. The best model, Extra Trees Regressor, outperformed naive and moving-average baselines and powers dashboard insights, demand forecasts, and reorder recommendations.

2-minute explanation:

The project solves a common retail planning problem: stores need to know what demand may look like over the next 7, 14, or 30 days so they can reorder stock without overbuying. I used a public Kaggle Indian Store dataset, built a flexible parser to detect date, store, product, sales, quantity, discount, and profit columns, then selected the most stable daily aggregation level based on sparsity. The forecasting pipeline creates lag features, rolling averages, group history features, calendar features, and approximate India-specific seasonality flags such as festival months and salary week. It compares simple baselines with Random Forest, Extra Trees, Gradient Boosting, and HistGradientBoosting using a time-based split, because random splits leak future time-series information. The frontend lets a user explore demand forecasts, inventory reorder points, store/category insights, product trends, and model metrics.

Technical explanation:

The pipeline uses automatic column detection, daily aggregation, time-based train/test split, feature engineering, model comparison, and inventory planning formulas. Models are evaluated using MAE, RMSE, MAPE, WMAPE, R2, and bias, with WMAPE preferred for business interpretation. The selected model artifacts and metrics are saved with Joblib/JSON. FastAPI exposes dashboard, filters, forecasts, inventory recommendations, insights, upload, and retrain endpoints.

Non-technical explanation:

RetailIQ India helps a retailer estimate future demand and decide how much inventory to reorder. It shows which products and stores are performing well, where demand is rising or falling, and whether current stock is likely to create stockout or overstock risk.
