from pydantic import BaseModel, Field
from typing import Any, Literal

Severity = Literal["critical", "high", "medium", "low", "info"]
Status = Literal["fail", "warn", "pass", "info"]
InputType = Literal["auto", "env", "package_json", "requirements", "pyproject", "mixed"]


class AnalyzeRequest(BaseModel):
    content: str = Field(min_length=1)
    input_type: InputType = "auto"
    project_name: str | None = None
    environment: str | None = None
    strict_mode: bool = False


class PackageItem(BaseModel):
    name: str
    version: str | None = None
    ecosystem: str
    scope: str = "runtime"
    source: str = "manifest"


class Finding(BaseModel):
    id: str
    title: str
    severity: Severity
    status: Status
    category: str
    line: int | None = None
    target: str | None = None
    description: str
    impact: str
    remediation: str
    safer_example: str | None = None
    confidence: float = Field(ge=0, le=1, default=0.8)


class AnalyzeResponse(BaseModel):
    score: int
    grade: str
    summary: str
    input_type: str
    package_count: int
    secret_signal_count: int
    severity_counts: dict[str, int]
    category_counts: dict[str, int]
    packages: list[PackageItem]
    findings: list[Finding]
    recommended_next_steps: list[str]
    ai_available: bool = False


class RuleInfo(BaseModel):
    id: str
    title: str
    category: str
    severity: Severity


class ExampleItem(BaseModel):
    id: str
    name: str
    input_type: InputType
    description: str
    content: str
