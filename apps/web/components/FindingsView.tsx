"use client";

import { useMemo, useState } from "react";
import type { AnalyzeResponse, Severity } from "../lib/api";
import { groupByCategory, SEVERITY_META, SEVERITY_ORDER } from "../lib/ui";
import { FindingCard } from "./FindingCard";

const SEVERITY_FILTERS: ("all" | Severity)[] = ["all", ...SEVERITY_ORDER];

export function FindingsView({ result }: { result: AnalyzeResponse }) {
  const [severity, setSeverity] = useState<"all" | Severity>("all");

  const filtered = useMemo(
    () => result.findings.filter((f) => severity === "all" || f.severity === severity),
    [result.findings, severity],
  );
  const grouped = groupByCategory(filtered);

  return (
    <div>
      <div className="filters">
        {SEVERITY_FILTERS.map((sev) => {
          const count = sev === "all" ? result.findings.length : result.severity_counts[sev] || 0;
          return (
            <button
              key={sev}
              className={`filter-pill ${severity === sev ? "active" : ""}`}
              onClick={() => setSeverity(sev)}
              style={sev !== "all" ? { color: severity === sev ? undefined : SEVERITY_META[sev].color } : undefined}
            >
              {sev === "all" ? "All" : SEVERITY_META[sev].label} · {count}
            </button>
          );
        })}
      </div>

      {grouped.length ? (
        grouped.map(([category, findings]) => (
          <div className="cat-group" key={category}>
            <h4>{category} · {findings.length}</h4>
            <div className="findings">
              {findings.map((finding) => (
                <FindingCard key={`${finding.id}-${finding.line}-${finding.target}`} finding={finding} />
              ))}
            </div>
          </div>
        ))
      ) : (
        <div className="empty"><h3>No findings at this severity</h3><p>Try a different severity filter.</p></div>
      )}
    </div>
  );
}
