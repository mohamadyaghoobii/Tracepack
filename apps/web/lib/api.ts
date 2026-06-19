export type Finding = {
  id: string;
  title: string;
  severity: "critical" | "high" | "medium" | "low" | "info";
  status: string;
  category: string;
  line?: number | null;
  target?: string | null;
  description: string;
  impact: string;
  remediation: string;
  safer_example?: string | null;
  confidence: number;
};

export type PackageItem = {
  name: string;
  version?: string | null;
  ecosystem: string;
  scope: string;
  source: string;
};

export type AnalyzeResponse = {
  score: number;
  grade: string;
  summary: string;
  input_type: string;
  package_count: number;
  secret_signal_count: number;
  severity_counts: Record<string, number>;
  category_counts: Record<string, number>;
  packages: PackageItem[];
  findings: Finding[];
  recommended_next_steps: string[];
  ai_available: boolean;
};

export type ExampleItem = {
  id: string;
  name: string;
  input_type: string;
  description: string;
  content: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function fetchExamples(): Promise<ExampleItem[]> {
  const response = await fetch(`${API_BASE}/api/examples`, { cache: "no-store" });
  if (!response.ok) throw new Error("Could not load examples");
  return response.json();
}

export async function analyzeContent(content: string, inputType: string): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content, input_type: inputType })
  });
  if (!response.ok) throw new Error("Analysis failed");
  return response.json();
}
