export type ChartPoint = Record<string, string | number | boolean | null>;

export type Filters = {
  stores: string[];
  products: string[];
  categories: string[];
  regions: string[];
  available_models: string[];
  horizon_options: number[];
};

export type DashboardData = {
  hero: string;
  forecast_target: string;
  aggregation_level?: string;
  total_sales: number;
  total_demand: number;
  total_transactions: number;
  stores_count: number;
  products_count: number;
  categories_count: number;
  date_range: string[];
  avg_daily_sales: number;
  top_category: string;
  top_store: string;
  model_status: string;
  forecast_quality?: string;
  best_model?: string;
  target_label?: string;
  rows_used?: number;
  feature_count?: number;
  last_trained_timestamp?: string;
  demo_data: boolean;
  warnings: string[];
  charts: Record<string, ChartPoint[]>;
};
