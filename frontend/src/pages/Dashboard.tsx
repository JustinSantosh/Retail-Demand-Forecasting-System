import { Boxes, CalendarDays, ChartNoAxesColumn, IndianRupee, Package, Store } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { BarListChart, TrendChart } from '../components/Charts';
import { ErrorState, LoadingState } from '../components/State';
import { MetricCard } from '../components/MetricCard';
import type { DashboardData } from '../types';
import { aggregationLabel, inCurrency, inNumber, modelLabel } from '../utils/format';

export function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');
  useEffect(() => {
    api.dashboard().then((value) => setData(value as DashboardData)).catch((err) => setError(err.message));
  }, []);
  if (error) return <ErrorState message={error} />;
  if (!data) return <LoadingState />;
  return (
    <div className="page">
      <section className="hero-band">
        <div>
          <h2>{data.hero}</h2>
          <p>{data.forecast_target}</p>
          {data.aggregation_level ? <p>Aggregation level: {data.aggregation_level}</p> : null}
        </div>
        <span className="status-pill">{data.forecast_quality ?? data.model_status}</span>
      </section>
      {data.warnings?.length ? <section className="insight-card compact">{data.warnings[0]}</section> : null}
      <div className="metric-grid">
        <MetricCard label="Total sales" value={inCurrency.format(data.total_sales)} icon={IndianRupee} />
        <MetricCard label="Total demand" value={inNumber.format(data.total_demand)} icon={Boxes} helper={data.forecast_target.replace('Forecast target: ', '')} />
        <MetricCard label="Transactions" value={inNumber.format(data.total_transactions)} icon={ChartNoAxesColumn} />
        <MetricCard label="Stores / regions" value={inNumber.format(data.stores_count)} icon={Store} />
        <MetricCard label="Products" value={inNumber.format(data.products_count)} icon={Package} />
        <MetricCard label="Date range" value={`${data.date_range[0]} to ${data.date_range[1]}`} icon={CalendarDays} />
      </div>
      <section className="panel wide">
        <div className="panel-title"><h3>Model Status</h3><span>{data.model_status}</span></div>
        <div className="status-grid">
          <div><span>Best model</span><strong>{modelLabel(data.best_model)}</strong></div>
          <div><span>Forecast quality</span><strong>{data.forecast_quality ?? 'N/A'}</strong></div>
          <div><span>Target</span><strong>{data.target_label ?? data.forecast_target.replace('Forecast target: ', '')}</strong></div>
          <div><span>Aggregation</span><strong>{aggregationLabel(data.aggregation_level)}</strong></div>
          <div><span>Rows used</span><strong>{data.rows_used ? inNumber.format(data.rows_used) : 'N/A'}</strong></div>
          <div><span>Last trained</span><strong>{data.last_trained_timestamp ? new Date(data.last_trained_timestamp).toLocaleString() : 'N/A'}</strong></div>
        </div>
      </section>
      <section className="panel wide">
        <div className="panel-title">
          <h3>Sales Over Time</h3>
          <span>Average daily sales {inCurrency.format(data.avg_daily_sales)}</span>
        </div>
        <TrendChart data={data.charts.sales_trend} dataKey="sales_value" />
      </section>
      <div className="two-col">
        <section className="panel">
          <div className="panel-title"><h3>Sales by Category</h3><span>{data.top_category}</span></div>
          <BarListChart data={data.charts.category_sales} labelKey="category" valueKey="sales_value" />
        </section>
        <section className="panel">
          <div className="panel-title"><h3>Store Performance</h3><span>{data.top_store}</span></div>
          <BarListChart data={data.charts.store_sales} labelKey="store_key" valueKey="sales_value" />
        </section>
      </div>
    </div>
  );
}
