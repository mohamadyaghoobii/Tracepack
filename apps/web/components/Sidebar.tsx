import {
  IconAnalyze,
  IconDocs,
  IconExamples,
  IconFindings,
  IconInventory,
  IconOverview,
  IconRules,
} from "./icons";

export type ViewId = "overview" | "analyze" | "findings" | "inventory" | "rules" | "examples" | "about";

const ITEMS: { id: ViewId; label: string; icon: (p: { className?: string }) => JSX.Element }[] = [
  { id: "overview", label: "Overview", icon: IconOverview },
  { id: "analyze", label: "Analyze", icon: IconAnalyze },
  { id: "findings", label: "Findings", icon: IconFindings },
  { id: "inventory", label: "Inventory", icon: IconInventory },
  { id: "rules", label: "Rules", icon: IconRules },
  { id: "examples", label: "Examples", icon: IconExamples },
  { id: "about", label: "About", icon: IconDocs },
];

export function Sidebar({
  active,
  onSelect,
  findingCount,
}: {
  active: ViewId;
  onSelect: (id: ViewId) => void;
  findingCount: number | null;
}) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="mark">T</div>
        <div>
          <div className="name">Tracepack</div>
          <div className="sub">Secrets · SBOM · Dependencies</div>
        </div>
      </div>
      <nav className="nav">
        <div className="nav-label">Workspace</div>
        {ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              className={`nav-item ${active === item.id ? "active" : ""}`}
              onClick={() => onSelect(item.id)}
            >
              <Icon />
              {item.label}
              {item.id === "findings" && findingCount != null ? <span className="count">{findingCount}</span> : null}
            </button>
          );
        })}
      </nav>
      <div className="sidebar-foot">
        <strong>OpsDeck module</strong>
        Standalone review tool with a stable JSON contract for OpsDeck ingestion.
      </div>
    </aside>
  );
}
