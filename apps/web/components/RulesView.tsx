"use client";

import { useMemo, useState } from "react";
import type { RuleInfo } from "../lib/api";
import { SeverityPill } from "./SeverityPill";

export function RulesView({ rules }: { rules: RuleInfo[] }) {
  const categories = useMemo(() => ["All", ...Array.from(new Set(rules.map((r) => r.category)))], [rules]);
  const [active, setActive] = useState("All");
  const filtered = rules.filter((r) => active === "All" || r.category === active);

  return (
    <div>
      <div className="filters">
        {categories.map((cat) => (
          <button key={cat} className={`filter-pill ${active === cat ? "active" : ""}`} onClick={() => setActive(cat)}>
            {cat}
          </button>
        ))}
      </div>
      <div className="card-grid">
        {filtered.map((rule) => (
          <div className="panel rule-card" key={rule.id}>
            <div className="panel-title" style={{ marginBottom: 8 }}>
              <span className="rid">{rule.id}</span>
              <SeverityPill severity={rule.severity} />
            </div>
            <h5>{rule.title}</h5>
            <p>{rule.description}</p>
            <span className="tag" style={{ marginTop: 12, alignSelf: "flex-start" }}>{rule.category}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
