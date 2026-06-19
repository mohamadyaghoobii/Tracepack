import type { AnalyzeResponse, Severity } from "../lib/api";
import { SEVERITY_META, SEVERITY_ORDER } from "../lib/ui";

const CATEGORY_COLORS = ["#818cf8", "#22d3ee", "#34d399", "#fbbf24", "#fb923c", "#f472b6", "#a78bfa", "#f87171"];

function Bars({ data, max }: { data: { name: string; value: number; color: string }[]; max: number }) {
  return (
    <div className="bar-list">
      {data.map((row) => (
        <div className="bar-row" key={row.name}>
          <span className="name">{row.name}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${max ? (row.value / max) * 100 : 0}%`, background: row.color }} />
          </div>
          <span className="num">{row.value}</span>
        </div>
      ))}
    </div>
  );
}

export function Breakdowns({ result }: { result: AnalyzeResponse }) {
  const sevData = SEVERITY_ORDER.map((s: Severity) => ({
    name: SEVERITY_META[s].label,
    value: result.severity_counts[s] || 0,
    color: SEVERITY_META[s].color,
  }));
  const sevMax = Math.max(1, ...sevData.map((d) => d.value));

  const catEntries = Object.entries(result.category_counts);
  const catData = catEntries.map(([name, value], i) => ({ name, value, color: CATEGORY_COLORS[i % CATEGORY_COLORS.length] }));
  const catMax = Math.max(1, ...catData.map((d) => d.value));

  const pinEntries = Object.entries(result.inventory.pin_status_counts);

  return (
    <div className="breakdown-grid">
      <div className="panel">
        <div className="panel-title"><h3>Severity breakdown</h3></div>
        <Bars data={sevData} max={sevMax} />
      </div>
      <div className="panel">
        <div className="panel-title"><h3>Category breakdown</h3></div>
        {catData.length ? <Bars data={catData} max={catMax} /> : <p className="metric"><span className="foot">No findings</span></p>}
      </div>
      <div className="panel">
        <div className="panel-title"><h3>Ecosystems & pinning</h3></div>
        <div className="chips" style={{ marginBottom: 14 }}>
          {result.ecosystems_detected.length ? (
            result.ecosystems_detected.map((eco) => (
              <span className="chip" key={eco}>
                {eco}<strong>{result.inventory.ecosystems[eco] || 0}</strong>
              </span>
            ))
          ) : (
            <span className="chip">no packages</span>
          )}
        </div>
        <div className="chips">
          {pinEntries.length ? (
            pinEntries.map(([pin, count]) => (
              <span className="chip" key={pin} style={{ textTransform: "capitalize" }}>{pin}<strong>{count}</strong></span>
            ))
          ) : (
            <span className="chip">no version data</span>
          )}
        </div>
      </div>
    </div>
  );
}
