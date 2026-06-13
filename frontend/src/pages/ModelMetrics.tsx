import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { ErrorState, LoadingState } from '../components/State';
import { aggregationLabel, fixed, inNumber, modelLabel, pct } from '../utils/format';

export function ModelMetrics() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  useEffect(() => { api.modelMetrics().then(setData).catch((err) => setError(err.message)); }, []);
  if (error) return <ErrorState message={error} />;
  if (!data) return <LoadingState />;
  const best = data.model_comparison.find((row: any) => row.model === data.best_model);
  const naive = data.model_comparison.find((row: any) => row.model === 'naive_baseline');
  const moving = data.model_comparison.find((row: any) => row.model === 'moving_average');
  const improvement = (base?: number, current?: number) => (base && current ? ((base - current) / base) * 100 : null);
  const bestWins = best
    ? ['mae', 'rmse', 'wmape', 'r2', 'bias']
        .map((metric) => metric === 'r2' ? 'highest R2' : metric === 'bias' ? 'near-zero bias' : `lowest ${metric.toUpperCase()}`)
        .join(', ')
    : '';
  return (
    <div className="page">
      <section className="summary-strip">
        <strong>Best model: {modelLabel(data.best_model)}</strong>
        <span>Quality: {data.best_model_quality ?? 'N/A'}</span>
        <span>Target {data.target_label}</span>
        <span>Aggregation {aggregationLabel(data.aggregation_label ?? data.aggregation_level)}</span>
        <span>Features {data.feature_count ?? 0}</span>
        <span>Rows {data.dataset_summary.rows_used ? inNumber.format(data.dataset_summary.rows_used) : 0}</span>
      </section>
      <section className="insight-card">
        <strong>Forecast Quality</strong>
        <p>WMAPE is preferred for retail demand forecasting because MAPE can become unstable when actual demand is close to zero. The current WMAPE indicates {String(data.best_model_quality ?? 'current').toLowerCase()} forecast quality on noisy store-product daily demand.</p>
        <p>Forecasts are directional and should be combined with business judgment, especially for sparse store-product combinations.</p>
      </section>
      <section className="panel wide">
        <div className="panel-title"><h3>Improvement Over Baselines</h3><span>Dynamic from model metrics</span></div>
        <div className="status-grid">
          <div><span>MAE vs Naive</span><strong>{pct(improvement(naive?.mae, best?.mae))}</strong></div>
          <div><span>MAE vs Moving Avg</span><strong>{pct(improvement(moving?.mae, best?.mae))}</strong></div>
          <div><span>RMSE vs Naive</span><strong>{pct(improvement(naive?.rmse, best?.rmse))}</strong></div>
          <div><span>RMSE vs Moving Avg</span><strong>{pct(improvement(moving?.rmse, best?.rmse))}</strong></div>
        </div>
      </section>
      <section className="panel wide">
        <div className="panel-title"><h3>Model Comparison</h3><span>Time-based split</span></div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>MAPE</th><th>WMAPE</th><th>R2</th><th>Bias</th></tr></thead>
            <tbody>
              {data.model_comparison.map((row: any) => (
                <tr key={row.model} className={row.model === data.best_model ? 'best-row' : ''}>
                  <td>{modelLabel(row.model)} {row.model === data.best_model ? <span className="best-badge">Best</span> : null}</td>
                  <td>{fixed(row.mae)}</td><td>{fixed(row.rmse)}</td><td>{pct(row.mape)}</td><td>{pct(row.wmape)}</td><td>{fixed(row.r2, 3)}</td><td>{fixed(row.bias)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">{modelLabel(data.best_model)} is selected as the best model because it has {bestWins} among tested models.</p>
      </section>
      <section className="insight-list">
        {Object.entries(data.metric_explanations).map(([key, value]) => <article key={key}><strong>{key.toUpperCase()}</strong> {value as string}</article>)}
      </section>
    </div>
  );
}
