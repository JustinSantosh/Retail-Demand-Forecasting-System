export const inNumber = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
export const inCurrency = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });

export function pct(value?: number | null) {
  return typeof value === 'number' ? `${value.toFixed(2)}%` : 'N/A';
}

export function fixed(value?: number | null, digits = 2) {
  return typeof value === 'number' ? value.toFixed(digits) : 'N/A';
}

export function modelLabel(name?: string | null) {
  if (!name) return 'N/A';
  const labels: Record<string, string> = {
    naive_baseline: 'Naive Baseline',
    moving_average: 'Moving Average',
    random_forest: 'Random Forest',
    random_forest_log: 'Random Forest Log',
    extra_trees: 'Extra Trees',
    extra_trees_log: 'Extra Trees Log',
    gradient_boosting: 'Gradient Boosting',
    gradient_boosting_log: 'Gradient Boosting Log',
    hist_gradient_boosting: 'Histogram Gradient Boosting',
    hist_gradient_boosting_log: 'Histogram Gradient Boosting Log',
  };
  return labels[name] ?? name.replace(/_/g, ' ').replace(/\b\w/g, (letter: string) => letter.toUpperCase());
}

export function aggregationLabel(value?: string | null) {
  if (!value) return 'N/A';
  return value
    .replace(/_/g, ' ')
    .replace('daily', 'daily')
    .replace(/\b\w/g, (letter: string) => letter.toUpperCase());
}
