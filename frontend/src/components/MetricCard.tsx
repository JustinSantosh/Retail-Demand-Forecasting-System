import { LucideIcon } from 'lucide-react';

type Props = {
  label: string;
  value: string;
  helper?: string;
  icon: LucideIcon;
};

export function MetricCard({ label, value, helper, icon: Icon }: Props) {
  return (
    <section className="metric-card">
      <div className="metric-icon">
        <Icon size={18} aria-hidden />
      </div>
      <div>
        <p className="metric-label">{label}</p>
        <strong>{value}</strong>
        {helper ? <span>{helper}</span> : null}
      </div>
    </section>
  );
}

