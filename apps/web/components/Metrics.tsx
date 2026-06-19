import type { AnalyzeResponse } from "../lib/api";
import { IconBox, IconCheck, IconKey, IconShield } from "./icons";

export function Metrics({ result }: { result: AnalyzeResponse }) {
  const cards = [
    {
      label: "Dependencies",
      value: result.package_count,
      foot: result.ecosystems_detected.join(", ") || "no ecosystems",
      icon: <IconBox />,
    },
    {
      label: "Secret signals",
      value: result.secret_signal_count,
      foot: result.secret_signal_count ? "redacted in output" : "none detected",
      icon: <IconKey />,
    },
    {
      label: "Checks failed",
      value: result.checks_failed,
      foot: `${result.checks_passed} checks passed`,
      icon: <IconShield />,
    },
    {
      label: "Input type",
      value: result.input_type,
      foot: "parser route used",
      icon: <IconCheck />,
    },
  ];
  return (
    <div className="metric-grid">
      {cards.map((card) => (
        <div className="metric" key={card.label}>
          <div className="label">{card.icon}{card.label}</div>
          <div className="value">{card.value}</div>
          <div className="foot">{card.foot}</div>
        </div>
      ))}
    </div>
  );
}
