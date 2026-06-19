"use client";

import { useState } from "react";
import type { AnalyzeResponse } from "../lib/api";
import { fetchAISummary } from "../lib/api";
import { sortFindings } from "../lib/ui";
import { Breakdowns } from "./Breakdowns";
import { FindingCard } from "./FindingCard";
import { IconSpark } from "./icons";
import { Metrics } from "./Metrics";
import { ScoreCard } from "./ScoreCard";

export function Overview({ result, onViewFindings }: { result: AnalyzeResponse; onViewFindings: () => void }) {
  const [summary, setSummary] = useState("");
  const [loadingAI, setLoadingAI] = useState(false);
  const topFindings = sortFindings(result.findings).slice(0, 3);

  async function runSummary() {
    setLoadingAI(true);
    try {
      setSummary(await fetchAISummary(result));
    } catch {
      setSummary("AI summary is unavailable. The deterministic analysis above is complete on its own.");
    } finally {
      setLoadingAI(false);
    }
  }

  return (
    <>
      <div className="results-grid">
        <ScoreCard result={result} />
        <Metrics result={result} />
      </div>

      <Breakdowns result={result} />

      <div className="breakdown-grid" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <div className="panel">
          <div className="panel-title">
            <h3>Recommended next steps</h3>
          </div>
          <ol className="prose" style={{ paddingLeft: 18, margin: 0 }}>
            {result.recommended_next_steps.map((step) => <li key={step}>{step}</li>)}
          </ol>
        </div>
        <div className="panel">
          <div className="panel-title">
            <h3>Risk summary</h3>
            <span className="hint">{result.ai_available ? "AI provider active" : "deterministic"}</span>
          </div>
          {summary ? (
            <pre className="prose" style={{ whiteSpace: "pre-wrap", margin: 0, fontFamily: "inherit" }}>{summary}</pre>
          ) : (
            <p className="prose" style={{ marginTop: 0 }}>
              Generate a plain-language summary of the risk posture. Runs locally with no API key required;
              only redacted findings are used.
            </p>
          )}
          <button className="btn" style={{ marginTop: 14 }} onClick={runSummary} disabled={loadingAI}>
            {loadingAI ? <span className="spinner" /> : <IconSpark className="" />}
            {loadingAI ? "Summarizing…" : "Generate summary"}
          </button>
        </div>
      </div>

      {topFindings.length ? (
        <div className="panel" style={{ marginTop: 18 }}>
          <div className="panel-title">
            <h3>Top findings</h3>
            <button className="btn ghost" onClick={onViewFindings}>View all {result.findings.length} →</button>
          </div>
          <div className="findings">
            {topFindings.map((finding) => (
              <FindingCard key={`${finding.id}-${finding.line}-${finding.target}`} finding={finding} />
            ))}
          </div>
        </div>
      ) : null}
    </>
  );
}
