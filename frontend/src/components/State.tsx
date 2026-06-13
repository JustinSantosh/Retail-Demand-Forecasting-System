export function LoadingState() {
  return <div className="state">Loading RetailIQ data...</div>;
}

export function ErrorState({ message }: { message: string }) {
  return <div className="state error">Unable to load data: {message}</div>;
}

export function EmptyState({ message }: { message: string }) {
  return <div className="state">{message}</div>;
}

