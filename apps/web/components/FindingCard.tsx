import type { Finding } from "../lib/api";

export function FindingCard({ finding }: { finding: Finding }) {
  return (
    <article className={`finding severity-${finding.severity}`}>
      <div className="finding-head">
        <div>
          <span className="tag">{finding.category}</span>
          <h3>{finding.title}</h3>
        </div>
        <span className="severity">{finding.severity}</span>
      </div>
      <p>{finding.description}</p>
      <div className="finding-grid">
        <div>
          <strong>Impact</strong>
          <p>{finding.impact}</p>
        </div>
        <div>
          <strong>Remediation</strong>
          <p>{finding.remediation}</p>
        </div>
      </div>
      {finding.safer_example ? <pre>{finding.safer_example}</pre> : null}
    </article>
  );
}
