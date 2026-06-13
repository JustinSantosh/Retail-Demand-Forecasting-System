import { UploadCloud, Wand2 } from 'lucide-react';
import { useState } from 'react';
import { api } from '../api/client';

export function UploadDataset() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const run = async (mode: 'upload' | 'retrain') => {
    setBusy(true);
    try {
      setResult(mode === 'upload' && file ? await api.upload(file) : await api.retrain());
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="page">
      <section className="panel">
        <div className="panel-title"><h3>Dataset</h3><span>CSV upload and retraining</span></div>
        <div className="instruction-grid">
          <article>
            <strong>Expected file name</strong>
            <span>backend/data/indian_store_data.csv</span>
          </article>
          <article>
            <strong>Supported columns</strong>
            <span>date, store/region, product/category, quantity/sales, discount, profit</span>
          </article>
          <article>
            <strong>Column detection</strong>
            <span>RetailIQ detects usable columns and falls back to the closest stable aggregation level.</span>
          </article>
        </div>
        <div className="upload-row">
          <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          <button disabled={!file || busy} onClick={() => run('upload')} title="Upload CSV"><UploadCloud size={16} />Upload</button>
          <button disabled={busy} onClick={() => run('retrain')} title="Retrain model"><Wand2 size={16} />Retrain</button>
        </div>
      </section>
      {result ? (
        <section className="panel wide">
          <div className="panel-title"><h3>Training Summary</h3><span>{result.best_model}</span></div>
          <div className="status-grid">
            <div><span>Rows loaded</span><strong>{result.rows_loaded?.toLocaleString('en-IN')}</strong></div>
            <div><span>Rows after cleaning</span><strong>{result.rows_after_cleaning?.toLocaleString('en-IN')}</strong></div>
            <div><span>Date column</span><strong>{result.detected_columns?.date ?? 'N/A'}</strong></div>
            <div><span>Product/category column</span><strong>{result.detected_columns?.sub_category ?? result.detected_columns?.product ?? result.detected_columns?.category ?? 'N/A'}</strong></div>
            <div><span>Target column</span><strong>{result.target_column ?? 'N/A'}</strong></div>
            <div><span>Aggregation level</span><strong>{result.aggregation_label ?? result.aggregation_level ?? 'N/A'}</strong></div>
            <div><span>Training status</span><strong>{result.best_model ? 'Complete' : 'Pending'}</strong></div>
          </div>
        </section>
      ) : null}
    </div>
  );
}
