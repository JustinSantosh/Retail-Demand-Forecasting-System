import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export function TrendChart({ data, dataKey = 'target' }: { data: any[]; dataKey?: string }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <AreaChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" minTickGap={24} />
        <YAxis />
        <Tooltip />
        <Area type="monotone" dataKey={dataKey} stroke="#0f766e" fill="#99f6e4" />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function BarListChart({ data, labelKey, valueKey = 'target' }: { data: any[]; labelKey: string; valueKey?: string }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey={labelKey} minTickGap={16} />
        <YAxis />
        <Tooltip />
        <Bar dataKey={valueKey} fill="#ea580c" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function ForecastChart({ historical, forecast }: { historical: any[]; forecast: any[] }) {
  const merged = [
    ...historical.map((p) => ({ date: p.date, actual: p.target, forecast: null })),
    ...forecast.map((p) => ({ date: p.date, actual: null, forecast: p.forecast })),
  ];
  return (
    <ResponsiveContainer width="100%" height={280}>
      <ComposedChart data={merged}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" minTickGap={24} />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="actual" stroke="#0f766e" dot={false} />
        <Line type="monotone" dataKey="forecast" stroke="#ea580c" dot={false} strokeWidth={2} />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

export function ActualPredictedChart({ data }: { data: any[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" minTickGap={24} />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="actual" stroke="#334155" dot={false} />
        <Line type="monotone" dataKey="predicted" stroke="#0f766e" dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}

