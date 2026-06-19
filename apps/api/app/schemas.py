from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low", "info"]
Status = Literal["fail", "warn", "pass", "info"]
InputType = Literal[
    "auto",
    "env",
    "package_json",
    "package_lock",
    "requirements",
    "pyproject",
    "pipfile",
    "npmrc",
    "sbom_json",
    "generic",
]
Category = Literal[
    "Secrets",
    "Dependency Hygiene",
    "Supply Chain",
    "SBOM",
    "Package Scripts",
    "Configuration",
    "License & Metadata",
    "Maintainability",
    "Parser",
]
PinStatus = Literal["pinned", "ranged", "floating", "missing", "url", "git", "local"]


class AnalyzeRequest(BaseModel):
    content: str = Field(min_length=1, max_length=400_000)
    input_type: InputType = "auto"
    project_name: str | None = None
    ecosystem: str | None = None
    environment: str | None = None
    strict_mode: bool = False
    enabled_categories: list[str] | None = None


class PackageItem(BaseModel):
    name: str
    version: str | None = None
    specifier: str | None = None
    ecosystem: str
    scope: str = "runtime"
    source: str = "manifest"
    line: int | None = None
    pin_status: PinStatus = "pinned"
    is_dev: bool = False


class SecretMatch(BaseModel):
    type: str
    key: str | None = None
    line: int | None = None
    redacted_value: str
    context: str | None = None
    confidence: float = Field(ge=0, le=1, default=0.8)


class Finding(BaseModel):
    id: str
    title: str
    severity: Severity
    status: Status
    category: Category
    input_type: str | None = None
    ecosystem: str | None = None
    package_name: str | None = None
    line: int | None = None
    target: str | None = None
    evidence: str | None = None
    description: str
    impact: str
    remediation: str
    safer_example: str | None = None
    confidence: float = Field(ge=0, le=1, default=0.8)
    references: list[str] = Field(default_factory=list)


class ScoreBreakdown(BaseModel):
    rule_id: str
    title: str
    severity: Severity
    points: int


class InventorySummary(BaseModel):
    dependencies_analyzed: int
    ecosystems: dict[str, int]
    pin_status_counts: dict[str, int]
    dev_dependency_count: int


class AnalyzeResponse(BaseModel):
    schema_version: str = "1.0"
    project_name: str | None = None
    score: int
    grade: str
    summary: str
    score_explanation: list[ScoreBreakdown]
    input_type: str
    ecosystems_detected: list[str]
    inventory: InventorySummary
    package_count: int
    secret_signal_count: int
    checks_passed: int
    checks_failed: int
    severity_counts: dict[str, int]
    category_counts: dict[str, int]
    packages: list[PackageItem]
    secret_findings: list[Finding]
    findings: list[Finding]
    recommended_next_steps: list[str]
    ai_available: bool = False


class RuleInfo(BaseModel):
    id: str
    title: str
    category: Category
    severity: Severity
    description: str


class ExampleItem(BaseModel):
    id: str
    name: str
    input_type: InputType
    description: str
    intent: Literal["risky", "hardened", "reference"] = "risky"
    content: str


class AISummaryRequest(BaseModel):
    result: AnalyzeResponse


class AIRemediateRequest(BaseModel):
    finding: Finding


class AIResponse(BaseModel):
    provider: str
    available: bool
    content: str
