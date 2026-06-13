import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { BarListChart } from '../components/Charts';
import { ErrorState, LoadingState } from '../components/State';

export function StoreInsights() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  useEffect(() => { api.insights().then(setData).catch((err) => setError(err.message)); }, []);
  if (error) return <ErrorState message={error} />;
  if (!data) return <LoadingState />;
  return (
    <div className="page">
      <div className="two-col">
        <section className="panel"><div className="panel-title"><h3>Store Performance</h3><span>Highest demand</span></div><BarListChart data={data.top_stores} labelKey="store_key" /></section>
        <section className="panel"><div className="panel-title"><h3>Category Mix</h3><span>Demand contribution</span></div><BarListChart data={data.top_categories} labelKey="category" /></section>
      </div>
      <section className="panel wide">
        <div className="panel-title"><h3>Seasonality Signals</h3><span>Weekend, festival, and salary-week effects</span></div>
        <p className="note">Festival and salary-week flags are approximate and should be refined before production use.</p>
      </section>
      <div className="panel-title loose"><h3>Business Notes</h3><span>Directional interpretation</span></div>
      <section className="insight-list">
        {data.insight_examples.map((text: string) => <article key={text}>{text}</article>)}
        <article>Weekend uplift: {data.weekend_vs_weekday.weekend_uplift_pct.toFixed(2)}%</article>
        <article>Profit margin proxy: {data.profit_insights.avg_margin_proxy.toFixed(2)}%</article>
      </section>
    </div>
  );
}
