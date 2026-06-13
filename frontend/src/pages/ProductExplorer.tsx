import { Search } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { TrendChart } from '../components/Charts';
import { ErrorState, LoadingState } from '../components/State';
import type { Filters } from '../types';

export function ProductExplorer() {
  const [filters, setFilters] = useState<Filters | null>(null);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [product, setProduct] = useState('');
  const load = () => api.productExplorer(new URLSearchParams(product ? { product } : {})).then(setData).catch((err) => setError(err.message));
  useEffect(() => { api.filters().then((value) => setFilters(value as Filters)).catch((err) => setError(err.message)); }, []);
  useEffect(() => {
    void load();
  }, [product]);
  if (error) return <ErrorState message={error} />;
  if (!filters || !data) return <LoadingState />;
  return (
    <div className="page">
      <section className="toolbar">
        <select value={product} onChange={(e) => setProduct(e.target.value)}><option value="">All products</option>{filters.products.slice(0, 200).map((x) => <option key={x}>{x}</option>)}</select>
        <button onClick={load} title="Search product"><Search size={16} />Search</button>
      </section>
      <div className="summary-strip">
        <strong>Demand pattern: {data.demand_classification}</strong>
        <span>Trend {data.recent_trend}</span>
        <span>Recommended action: {data.suggested_action}</span>
        <span>Volatility {data.volatility.toFixed(1)}</span>
      </div>
      <section className="panel wide">
        <div className="panel-title"><h3>Product Demand History</h3><span>{data.product}</span></div>
        <TrendChart data={data.historical_demand} />
        <p className="note">Volatility measures how much demand fluctuates over time. Higher volatility requires higher safety stock.</p>
      </section>
    </div>
  );
}
