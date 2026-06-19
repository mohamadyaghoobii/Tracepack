from __future__ import annotations

from app.schemas import Finding, ScoreBreakdown

SEVERITY_WEIGHT = {"critical": 32, "high": 18, "medium": 9, "low": 3, "info": 0}


def grade_for(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def score_findings(findings: list[Finding]) -> tuple[int, str, list[ScoreBreakdown]]:
    score = 100
    breakdown: list[ScoreBreakdown] = []
    for finding in findings:
        if finding.status in {"pass", "info"}:
            continue
        points = round(SEVERITY_WEIGHT[finding.severity] * finding.confidence)
        if points <= 0:
            continue
        score -= points
        breakdown.append(
            ScoreBreakdown(rule_id=finding.id, title=finding.title, severity=finding.severity, points=points)
        )
    score = max(0, min(100, score))
    breakdown.sort(key=lambda item: item.points, reverse=True)
    return score, grade_for(score), breakdown
