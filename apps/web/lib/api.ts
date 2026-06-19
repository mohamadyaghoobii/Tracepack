export type Severity = "critical" | "high" | "medium" | "low" | "info";
export type Status = "fail" | "warn" | "pass" | "info";

export type Finding = {
  id: string;
  title: string;
  severity: Severity;
  status: Status;
  category: string;
  input_type?: string | null;
  ecosystem?: string | null;
  package_name?: string | null;
  line?: number | null;
  target?: string | null;
  evidence?: string | null;
  description: string;
  impact: string;
  remediation: string;
  safer_example?: string | null;
  confidence: number;
  references: string[];
};

export type PackageItem = {
  name: string;
  version?: string | null;
  specifier?: string | null;
  ecosystem: string;
  scope: string;
  source: string;
  line?: number | null;
  pin_status: "pinned" | "ranged" | "floating" | "missing" | "url" | "git" | "local";
  is_dev: boolean;
};

export type ScoreBreakdown = {
  rule_id: string;
  title: string;
  severity: Severity;
  points: number;
};

export type InventorySummary = {
  dependencies_analyzed: number;
  ecosystems: Record<string, number>;
  pin_status_counts: Record<string, number>;
  dev_dependency_count: number;
};

export type AnalyzeResponse = {
  schema_version: string;
  project_name?: string | null;
  score: number;
  grade: string;
  summary: string;
  score_explanation: ScoreBreakdown[];
  input_type: string;
  ecosystems_detected: string[];
  inventory: InventorySummary;
  package_count: number;
  secret_signal_count: number;
  checks_passed: number;
  checks_failed: number;
  severity_counts: Record<string, number>;
  category_counts: Record<string, number>;
  packages: PackageItem[];
  secret_findings: Finding[];
  findings: Finding[];
  recommended_next_steps: string[];
  ai_available: boolean;
};

export type ExampleItem = {
  id: string;
  name: string;
  input_type: string;
  description: string;
  intent: "risky" | "hardened" | "reference";
  content: string;
};

export type RuleInfo = {
  id: string;
  title: string;
  category: string;
  severity: Severity;
  description: string;
};

export type AnalyzeOptions = {
  inputType?: string;
  projectName?: string;
  strictMode?: boolean;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function getJSON<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!response.ok) throw new Error(`Request to ${path} failed (${response.status})`);
  return response.json();
}

export function fetchExamples(): Promise<ExampleItem[]> {
  return getJSON<ExampleItem[]>("/api/examples");
}

export function fetchRules(): Promise<RuleInfo[]> {
  return getJSON<RuleInfo[]>("/api/rules");
}

export async function analyzeContent(content: string, options: AnalyzeOptions = {}): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      content,
      input_type: options.inputType || "auto",
      project_name: options.projectName || null,
      strict_mode: Boolean(options.strictMode),
    }),
  });
  if (!response.ok) throw new Error(`Analysis failed (${response.status})`);
  return response.json();
}

export async function fetchAISummary(result: AnalyzeResponse): Promise<string> {
  const response = await fetch(`${API_BASE}/api/ai/summarize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ result }),
  });
  if (!response.ok) throw new Error("AI summary failed");
  return (await response.json()).content as string;
}
