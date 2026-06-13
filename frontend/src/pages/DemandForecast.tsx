import { RefreshCcw } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { ActualPredictedChart, ForecastChart } from '../components/Charts';
import { ErrorState, LoadingState } from '../components/State';
import type { Filters } from '../types';
import { aggregationLabel, modelLabel, pct } from '../utils/format';

export function DemandForecast() {
  const [filters, setFilters] = useState<Filters | null>(null);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ store: '', product: '', horizon: '14', model: 'best' });
  const load = () => {
    const params = new URLSearchParams(Object.entries(form).filter(([, v]) => v));
    api.forecast(params).then(setData).catch((err) => setError(err.message));
  };
  useEffect(() => {
    api.filters().then((value) => setFilters(value as Filters)).catch((err) => setError(err.message));
  }, []);
  useEffect(load, [form.store, form.product, form.horizon, form.model]);
  if (error) return <ErrorState message={error} />;
  if (!filters || !data) return <LoadingState />;
  const interpretation = data.trend === 'Rising'
    ? 'Demand is expected to rise. Consider increasing reorder quantity.'
    : data.trend === 'Falling'
      ? 'Demand is expected to decline. Avoid overstocking.'
      : 'Demand is expected to remain stable over the selected horizon. Maintain current inventory and continue weekly demand checks.';
  return (
    <div className="page">
      <section className="toolbar">
        <select value={form.store} onChange={(e) => setForm({ ...form, store: e.target.value })}><option value="">All stores</option>{filters.stores.map((x) => <option key={x}>{x}</option>)}</select>
        <select value={form.product} onChange={(e) => setForm({ ...form, product: e.target.value })}><option value="">All products</option>{filters.products.slice(0, 120).map((x) => <option key={x}>{x}</option>)}</select>
        <select value={form.horizon} onChange={(e) => setForm({ ...form, horizon: e.target.value })}>{filters.horizon_options.map((x) => <option key={x}>{x} days</option>)}</select>
        <select value={form.model} onChange={(e) => setForm({ ...form, model: e.target.value })}>{filters.available_models.map((x) => <option key={x}>{x}</option>)}</select>
        <button onClick={load} title="Refresh forecast"><RefreshCcw size={16} />Refresh</button>
      </section>
      <div className="summary-strip">
        <strong>{data.trend}</strong>
        <span>Forecast total {Math.round(data.forecast_total).toLocaleString('en-IN')}</span>
        <span>Average daily {Math.round(data.avg_daily_forecast).toLocaleString('en-IN')}</span>
        <span>Target {data.target_label}</span>
        <span>Aggregation {aggregationLabel(data.aggregation_level)}</span>
        <span>Model {modelLabel(data.model_used)}</span>
        {data.forecast_quality ? <span>Quality {data.forecast_quality}</span> : null}
        {data.wmape ? <span>WMAPE {pct(data.wmape)}</span> : null}
      </div>
      {data.quality_warning ? <section className="state error">{data.quality_warning}</section> : null}
      <section className="panel wide">
        <div className="panel-title"><h3>Historical and Forecast Demand</h3><span>{data.business_recommendation}</span></div>
        <ForecastChart historical={data.historical_series} forecast={data.forecast_series} />
        <p className="note">{interpretation}</p>
      </section>
      <section className="panel wide">
        <div className="panel-title"><h3>Actual vs Predicted</h3><span>Time-based test period</span></div>
        <ActualPredictedChart data={data.actual_vs_predicted} />
        <p className="note">This chart compares model predictions against the time-based test period. Large spikes may be harder to predict due to sparse store-product demand.</p>
      </section>
    </div>
  );
}
