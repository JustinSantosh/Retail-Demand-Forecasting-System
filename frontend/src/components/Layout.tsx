import { BarChart3, Boxes, Brain, Gauge, Home, PackageSearch, UploadCloud } from 'lucide-react';
import type { ReactNode } from 'react';

const nav = [
  { id: 'dashboard', label: 'Dashboard', icon: Home },
  { id: 'forecast', label: 'Demand Forecast', icon: BarChart3 },
  { id: 'inventory', label: 'Inventory Planner', icon: Boxes },
  { id: 'insights', label: 'Store Insights', icon: Gauge },
  { id: 'products', label: 'Product Explorer', icon: PackageSearch },
  { id: 'metrics', label: 'Model Metrics', icon: Brain },
  { id: 'upload', label: 'Upload Dataset', icon: UploadCloud },
];

export function Layout({ page, setPage, children }: { page: string; setPage: (id: string) => void; children: ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span>RI</span>
          <div>
            <strong>RetailIQ India</strong>
            <small>India retail demand forecasting and inventory planning</small>
          </div>
        </div>
        <nav>
          {nav.map((item) => {
            const Icon = item.icon;
            return (
              <button key={item.id} className={page === item.id ? 'active' : ''} onClick={() => setPage(item.id)} title={item.label}>
                <Icon size={18} aria-hidden />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </aside>
      <main>
        <header className="topbar">
          <div>
            <p>India retail demand forecasting and inventory planning</p>
            <h1>RetailIQ India</h1>
          </div>
        </header>
        {children}
      </main>
    </div>
  );
}
