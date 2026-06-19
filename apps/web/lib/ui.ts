import type { Finding, Severity } from "./api";

export const SEVERITY_ORDER: Severity[] = ["critical", "high", "medium", "low", "info"];

export const SEVERITY_META: Record<Severity, { label: string; color: string; soft: string }> = {
  critical: { label: "Critical", color: "var(--sev-critical)", soft: "var(--sev-critical-soft)" },
  high: { label: "High", color: "var(--sev-high)", soft: "var(--sev-high-soft)" },
  medium: { label: "Medium", color: "var(--sev-medium)", soft: "var(--sev-medium-soft)" },
  low: { label: "Low", color: "var(--sev-low)", soft: "var(--sev-low-soft)" },
  info: { label: "Info", color: "var(--sev-info)", soft: "var(--sev-info-soft)" },
};

export const PIN_LABELS: Record<string, string> = {
  pinned: "Pinned",
  ranged: "Ranged",
  floating: "Floating",
  missing: "Missing",
  url: "URL",
  git: "Git",
  local: "Local",
};

export function gradeTone(grade: string): string {
  if (grade === "A") return "var(--sev-low)";
  if (grade === "B") return "#34d399";
  if (grade === "C") return "var(--sev-medium)";
  if (grade === "D") return "var(--sev-high)";
  return "var(--sev-critical)";
}

export function sortFindings(findings: Finding[]): Finding[] {
  const rank = (s: Severity) => SEVERITY_ORDER.indexOf(s);
  return [...findings].sort((a, b) => rank(a.severity) - rank(b.severity) || a.category.localeCompare(b.category));
}

export function groupByCategory(findings: Finding[]): [string, Finding[]][] {
  const map = new Map<string, Finding[]>();
  for (const finding of sortFindings(findings)) {
    const list = map.get(finding.category) || [];
    list.push(finding);
    map.set(finding.category, list);
  }
  return Array.from(map.entries());
}
