import { Calculator } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { RiskBadge } from '../components/RiskBadge';
import { ErrorState, LoadingState } from '../components/State';
import type { Filters } from '../types';

export function InventoryPlanner() {
  const [filters, setFilters] = useState<Filters | null>(null);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ store: '', product: '', current_stock: '300', lead_time: '3', service_level: 'balanced' });
  const load = () => api.inventory(new URLSearchParams(Object.entries(form).filter(([, v]) => v))).then(setData).catch((err) => setError(err.message));
  useEffect(() => { api.filters().then((value) => setFilters(value as Filters)).catch((err) => setError(err.message)); }, []);
  useEffect(() => {
    void load();
  }, [form.store, form.product, form.current_stock, form.lead_time, form.service_level]);
  if (error) return <ErrorState message={error} />;
  if (!filters || !data) return <LoadingState />;
  return (
    <div className="page">
      <section className="toolbar">
        <select value={form.store} onChange={(e) => setForm({ ...form, store: e.target.value })}><option value="">All stores</option>{filters.stores.map((x) => <option key={x}>{x}</option>)}</select>
        <select value={form.product} onChange={(e) => setForm({ ...form, product: e.target.value })}><option value="">All products</option>{filters.products.slice(0, 120).map((x) => <option key={x}>{x}</option>)}</select>
        <label><span>Current stock</span><input type="number" value={form.current_stock} onChange={(e) => setForm({ ...form, current_stock: e.target.value })} aria-label="Current stock" /></label>
        <label><span>Lead time days</span><input type="number" value={form.lead_time} onChange={(e) => setForm({ ...form, lead_time: e.target.value })} aria-label="Lead time days" /></label>
        <label><span>Service level</span><select value={form.service_level} onChange={(e) => setForm({ ...form, service_level: e.target.value })}><option>balanced</option><option>conservative</option><option>aggressive</option></select></label>
        <button onClick={load} title="Calculate recommendation"><Calculator size={16} />Calculate</button>
      </section>
      <section className="inventory-grid">
        {[
          ['Forecast demand during lead time', data.forecast_demand],
          ['Safety stock', data.safety_stock],
          ['Reorder point', data.reorder_point],
          ['Recommended reorder quantity', data.reorder_quantity],
        ].map(([label, value]) => (
          <div className="inventory-tile" key={label as string}><span>{label as string}</span><strong>{Math.round(value as number).toLocaleString('en-IN')}</strong></div>
        ))}
      </section>
      <section className="panel">
        <div className="risk-row"><RiskBadge value={data.stockout_risk} /><RiskBadge value={data.overstock_risk} /></div>
        <p className="explain">{data.explanation}</p>
        <p className="note">Reorder point = forecast demand during lead time + safety stock. Reorder quantity = max(0, reorder point - current stock).</p>
      </section>
      <section className="insight-card">
        RetailIQ recommends reorder quantity based on forecasted demand, lead time, and safety stock. This is a planning estimate, not a replacement for live inventory systems.
      </section>
    </div>
  );
}
