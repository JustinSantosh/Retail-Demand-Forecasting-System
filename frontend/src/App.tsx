import { useState } from 'react';
import type { ReactElement } from 'react';
import { Layout } from './components/Layout';
import { Dashboard } from './pages/Dashboard';
import { DemandForecast } from './pages/DemandForecast';
import { InventoryPlanner } from './pages/InventoryPlanner';
import { ModelMetrics } from './pages/ModelMetrics';
import { ProductExplorer } from './pages/ProductExplorer';
import { StoreInsights } from './pages/StoreInsights';
import { UploadDataset } from './pages/UploadDataset';

const pages: Record<string, ReactElement> = {
  dashboard: <Dashboard />,
  forecast: <DemandForecast />,
  inventory: <InventoryPlanner />,
  insights: <StoreInsights />,
  products: <ProductExplorer />,
  metrics: <ModelMetrics />,
  upload: <UploadDataset />,
};

export default function App() {
  const [page, setPage] = useState('dashboard');
  return (
    <Layout page={page} setPage={setPage}>
      {pages[page]}
    </Layout>
  );
}
