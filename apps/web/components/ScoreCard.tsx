import type { AnalyzeResponse } from "../lib/api";
import { gradeTone } from "../lib/ui";

export function ScoreCard({ result }: { result: AnalyzeResponse }) {
  const radius = 68;
  const circumference = 2 * Math.PI * radius;
  const dash = (result.score / 100) * circumference;
  const tone = gradeTone(result.grade);
  return (
    <div className="panel score-card">
      <div className="gauge">
        <svg width="156" height="156">
          <circle cx="78" cy="78" r={radius} stroke="rgba(148,163,184,0.16)" strokeWidth="11" fill="none" />
          <circle
            cx="78"
            cy="78"
            r={radius}
            stroke={tone}
            strokeWidth="11"
            fill="none"
            strokeLinecap="round"
            strokeDasharray={`${dash} ${circumference}`}
          />
        </svg>
        <div className="inner">
          <div className="grade" style={{ color: tone }}>{result.grade}</div>
          <div className="score">{result.score} / 100</div>
        </div>
      </div>
      <p className="summary">{result.summary}</p>
    </div>
  );
}
