"use client";

import { useEffect, useMemo, useState } from "react";
import { analyzeContent, fetchExamples, type AnalyzeResponse, type ExampleItem } from "../lib/api";
import { Shell } from "../components/Shell";
import { MetricCard } from "../components/MetricCard";
import { FindingCard } from "../components/FindingCard";

const starter = `API_TOKEN=demo_token_replace_me
flask
requests>=2.0
`;

export default function Home() {
  const [examples, setExamples] = useState<ExampleItem[]>([]);
  const [content, setContent] = useState(starter);
  const [inputType, setInputType] = useState("auto");
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchExamples().then(setExamples).catch(() => setError("Examples could not be loaded."));
  }, []);

  const sortedFindings = useMemo(() => {
    if (!result) return [];
    const order = { critical: 0, high: 1, medium: 2, low: 3, info: 4 } as const;
    return [...result.findings].sort((a, b) => order[a.severity] - order[b.severity]);
  }, [result]);

  async function runAnalysis() {
    setLoading(true);
    setError("");
    try {
      setResult(await analyzeContent(content, inputType));
    } catch {
      setError("Analysis failed. Check whether the API is running.");
    } finally {
      setLoading(false);
    }
  }

  function loadExample(id: string) {
    const example = examples.find((item) => item.id === id);
    if (!example) return;
    setContent(example.content);
    setInputType(example.input_type);
    setResult(null);
  }

  return (
    <Shell>
      <section className="hero">
        <div>
          <span className="eyebrow">Secret review + lightweight SBOM</span>
          <h1>Trace secrets, risky dependency patterns, and inventory gaps before they reach CI.</h1>
          <p>Tracepack reviews manifest files, requirements, and env-style inputs so teams can catch leaked keys and dependency drift early.</p>
        </div>
        <div className="hero-card">
          <span>Integration contract</span>
          <strong>OpsDeck ready</strong>
          <p>Stable JSON output for future run ingestion, reports, and workflow gates.</p>
        </div>
      </section>

      <section className="panel" id="analyze">
        <div className="panel-head">
          <div>
            <h2>Analyze input</h2>
            <p>Paste package.json, requirements.txt, .env-like content, or mixed dependency snippets.</p>
          </div>
          <div className="actions">
            <select onChange={(event) => loadExample(event.target.value)} defaultValue="">
              <option value="" disabled>Load example</option>
              {examples.map((example) => <option key={example.id} value={example.id}>{example.name}</option>)}
            </select>
            <select value={inputType} onChange={(event) => setInputType(event.target.value)}>
              <option value="auto">Auto</option>
              <option value="package_json">package.json</option>
              <option value="requirements">requirements.txt</option>
              <option value="env">.env</option>
              <option value="mixed">Mixed</option>
            </select>
            <button onClick={runAnalysis} disabled={loading}>{loading ? "Analyzing..." : "Run review"}</button>
          </div>
        </div>
        <textarea value={content} onChange={(event) => setContent(event.target.value)} spellCheck={false} />
        {error ? <p className="error">{error}</p> : null}
      </section>

      {result ? (
        <>
          <section className="metrics">
            <MetricCard label="Score" value={`${result.score} / ${result.grade}`} detail={result.summary} />
            <MetricCard label="Packages" value={result.package_count} detail="Detected dependency inventory items" />
            <MetricCard label="Secret signals" value={result.secret_signal_count} detail="Potentially sensitive values" />
            <MetricCard label="Input type" value={result.input_type} detail="Parser route used for this review" />
          </section>

          <section className="panel split" id="inventory">
            <div>
              <h2>Package inventory</h2>
              <p>Lightweight SBOM view extracted from the submitted manifest.</p>
              <div className="package-list">
                {result.packages.length ? result.packages.map((pkg) => (
                  <div key={`${pkg.ecosystem}-${pkg.name}-${pkg.version}`} className="package-row">
                    <strong>{pkg.name}</strong>
                    <span>{pkg.version || "unversioned"}</span>
                    <small>{pkg.ecosystem} · {pkg.scope}</small>
                  </div>
                )) : <p>No packages detected yet.</p>}
              </div>
            </div>
            <div>
              <h2>Severity mix</h2>
              <div className="bars">
                {Object.entries(result.severity_counts).map(([key, value]) => (
                  <div key={key} className="bar-row"><span>{key}</span><strong>{value}</strong></div>
                ))}
              </div>
            </div>
          </section>

          <section className="panel" id="findings">
            <div className="panel-head">
              <div>
                <h2>Findings</h2>
                <p>Grouped by severity, with remediation text ready for PR review comments.</p>
              </div>
            </div>
            <div className="findings">
              {sortedFindings.map((finding) => <FindingCard key={`${finding.id}-${finding.line}-${finding.target}`} finding={finding} />)}
            </div>
          </section>

          <section className="panel" id="roadmap">
            <h2>Recommended next steps</h2>
            <ul className="next-steps">
              {result.recommended_next_steps.map((step) => <li key={step}>{step}</li>)}
            </ul>
          </section>
        </>
      ) : null}
    </Shell>
  );
}
