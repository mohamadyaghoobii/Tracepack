"use client";

import { useState } from "react";
import type { Finding } from "../lib/api";
import { SEVERITY_META } from "../lib/ui";
import { IconCheck, IconCopy } from "./icons";
import { SeverityPill } from "./SeverityPill";

export function FindingCard({ finding }: { finding: Finding }) {
  const [copied, setCopied] = useState(false);
  const accent = SEVERITY_META[finding.severity].color;

  async function copyRemediation() {
    const text = finding.safer_example
      ? `${finding.remediation}\n\n${finding.safer_example}`
      : finding.remediation;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      /* clipboard unavailable */
    }
  }

  return (
    <article className="finding" style={{ borderLeftColor: accent }}>
      <div className="finding-top">
        <div className="title">
          <SeverityPill severity={finding.severity} />
          <h5>{finding.title}</h5>
        </div>
      </div>
      <p className="desc">{finding.description}</p>

      <div className="finding-meta">
        <span className="tag">{finding.category}</span>
        {finding.package_name ? <span className="tag mono">{finding.package_name}</span> : null}
        {finding.ecosystem ? <span className="tag">{finding.ecosystem}</span> : null}
        {finding.target ? <span className="tag mono">{finding.target}</span> : null}
        {finding.line ? <span className="tag">line {finding.line}</span> : null}
        <span className="tag">confidence {(finding.confidence * 100).toFixed(0)}%</span>
      </div>

      {finding.evidence ? <div className="evidence">{finding.evidence}</div> : null}

      <div className="finding-detail">
        <div>
          <h6>Impact</h6>
          <p>{finding.impact}</p>
        </div>
        <div>
          <h6>Remediation</h6>
          <p>{finding.remediation}</p>
        </div>
      </div>

      {finding.safer_example ? (
        <div className="safer">
          <div className="safer-head">
            <span>Safer example</span>
            <button className="btn ghost copy-btn" onClick={copyRemediation}>
              {copied ? <IconCheck /> : <IconCopy />}
              {copied ? "Copied" : "Copy fix"}
            </button>
          </div>
          <pre className="code">{finding.safer_example}</pre>
        </div>
      ) : null}

      {finding.references.length ? (
        <div className="refs">
          {finding.references.map((ref) => (
            <a key={ref} href={ref} target="_blank" rel="noreferrer">{new URL(ref).hostname} ↗</a>
          ))}
        </div>
      ) : null}
    </article>
  );
}
