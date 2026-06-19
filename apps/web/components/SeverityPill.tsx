import type { Severity } from "../lib/api";
import { SEVERITY_META } from "../lib/ui";

export function SeverityPill({ severity }: { severity: Severity }) {
  const meta = SEVERITY_META[severity];
  return (
    <span className="sev-pill" style={{ color: meta.color, background: meta.soft }}>
      <span style={{ width: 6, height: 6, borderRadius: "50%", background: meta.color }} />
      {meta.label}
    </span>
  );
}
