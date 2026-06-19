from __future__ import annotations

from collections import Counter

from app.analysis.catalog import make_finding, rule_count
from app.analysis.detect import detect_type
from app.analysis import parsers
from app.analysis.scoring import score_findings
from app.analysis.secrets import scan_secrets
from app.core.settings import get_settings
from app.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    Finding,
    InventorySummary,
    PackageItem,
)

_PARSERS = {
    "package_json": parsers.parse_package_json,
    "package_lock": parsers.parse_package_lock,
    "requirements": parsers.parse_requirements,
    "pyproject": parsers.parse_pyproject,
    "pipfile": parsers.parse_pipfile,
    "sbom_json": parsers.parse_sbom,
}

_SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _counts_by(findings: list[Finding], key) -> dict[str, int]:
    counter = Counter(key(finding) for finding in findings)
    return dict(counter)


def _severity_counts(findings: list[Finding]) -> dict[str, int]:
    counter = Counter(f.severity for f in findings)
    return {level: counter.get(level, 0) for level in _SEVERITY_ORDER}


def _inventory(packages: list[PackageItem]) -> InventorySummary:
    return InventorySummary(
        dependencies_analyzed=len(packages),
        ecosystems=dict(Counter(p.ecosystem for p in packages)),
        pin_status_counts=dict(Counter(p.pin_status for p in packages)),
        dev_dependency_count=sum(1 for p in packages if p.is_dev),
    )


def _next_steps(findings: list[Finding], packages: list[PackageItem]) -> list[str]:
    steps: list[str] = []
    categories = {f.category for f in findings if f.status in {"fail", "warn"}}
    if "Secrets" in categories:
        steps.append("Rotate every flagged credential and move it into a managed secret store.")
    if "Supply Chain" in categories:
        steps.append("Pin git and URL dependencies to immutable references and review install scripts.")
    if "Dependency Hygiene" in categories:
        steps.append("Pin floating versions and commit a lockfile so builds stay reproducible.")
    if "License & Metadata" in categories:
        steps.append("Declare license metadata to keep the SBOM and governance accurate.")
    if packages:
        steps.append("Generate a CycloneDX or SPDX SBOM in CI and attach it to release artifacts.")
    if not steps:
        steps.append("No blocking issues detected. Keep the lockfile current and re-run on each change.")
    return steps


def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    settings = get_settings()
    input_type = detect_type(request.content, request.input_type)

    findings: list[Finding] = []
    packages: list[PackageItem] = []

    secret_findings, secret_matches = scan_secrets(request.content, input_type)
    findings.extend(secret_findings)

    parser = _PARSERS.get(input_type)
    if parser:
        packages.extend(parser(request.content, findings))

    if input_type == "env" and secret_matches:
        findings.append(make_finding("config-env-committed", input_type=input_type))

    if not packages and input_type in {"generic", "env", "npmrc"} and not secret_matches:
        findings.append(make_finding("sbom-empty", input_type=input_type))
    elif packages and input_type in {"package_json", "requirements", "pyproject", "pipfile"}:
        findings.append(make_finding("dep-missing-lockfile", input_type=input_type))
        findings.append(make_finding("sbom-recommendation", input_type=input_type))

    if request.enabled_categories:
        allowed = set(request.enabled_categories)
        findings = [f for f in findings if f.category in allowed]

    if request.strict_mode:
        for finding in findings:
            if finding.severity == "medium" and finding.status == "warn":
                finding.status = "fail"

    findings.sort(key=lambda f: (_SEVERITY_ORDER[f.severity], f.category, f.id))

    score, grade, breakdown = score_findings(findings)
    severity_counts = _severity_counts(findings)
    category_counts = _counts_by(findings, lambda f: f.category)
    ecosystems = sorted({p.ecosystem for p in packages})
    inventory = _inventory(packages)

    triggered_rules = {f.id for f in findings if f.status in {"fail", "warn"}}
    checks_failed = len(triggered_rules)
    checks_passed = max(0, rule_count() - checks_failed)

    secret_count = len(secret_matches)
    summary = (
        f"Detected {inventory.dependencies_analyzed} dependencies across "
        f"{len(ecosystems) or 1} ecosystem(s), {secret_count} secret signal(s), "
        f"and {checks_failed} policy issue(s)."
    )

    return AnalyzeResponse(
        project_name=request.project_name,
        score=score,
        grade=grade,
        summary=summary,
        score_explanation=breakdown,
        input_type=input_type,
        ecosystems_detected=ecosystems,
        inventory=inventory,
        package_count=len(packages),
        secret_signal_count=secret_count,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        severity_counts=severity_counts,
        category_counts=category_counts,
        packages=packages,
        secret_findings=[f for f in findings if f.category == "Secrets"],
        findings=findings,
        recommended_next_steps=_next_steps(findings, packages),
        ai_available=settings.ai_enabled,
    )
