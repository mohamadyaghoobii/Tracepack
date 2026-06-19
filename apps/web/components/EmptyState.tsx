import { IconAnalyze } from "./icons";

export function EmptyState({
  title,
  message,
  actionLabel,
  onAction,
}: {
  title: string;
  message: string;
  actionLabel?: string;
  onAction?: () => void;
}) {
  return (
    <div className="empty">
      <IconAnalyze className="icon" />
      <h3>{title}</h3>
      <p>{message}</p>
      {actionLabel && onAction ? (
        <button className="btn primary" onClick={onAction}>{actionLabel}</button>
      ) : null}
    </div>
  );
}
