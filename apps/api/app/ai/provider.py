from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.settings import get_settings
from app.schemas import AIResponse, AnalyzeResponse, Finding


class AIProvider(ABC):
    name = "base"
    available = False

    @abstractmethod
    def summarize(self, result: AnalyzeResponse) -> str: ...

    @abstractmethod
    def remediate(self, finding: Finding) -> str: ...

    def respond(self, content: str) -> AIResponse:
        return AIResponse(provider=self.name, available=self.available, content=content)


class DeterministicProvider(AIProvider):
    """Default provider. Produces useful guidance locally without any network call.

    Findings already carry only redacted evidence, so nothing sensitive is exposed.
    """

    name = "none"
    available = False

    def summarize(self, result: AnalyzeResponse) -> str:
        sev = result.severity_counts
        priority = next((f for f in result.findings if f.severity in {"critical", "high"}), None)
        lines = [
            f"Risk score {result.score}/100 (grade {result.grade}) for input type '{result.input_type}'.",
            f"{result.package_count} dependencies analyzed, {result.secret_signal_count} secret signal(s) found.",
            f"Severity mix: {sev.get('critical', 0)} critical, {sev.get('high', 0)} high, "
            f"{sev.get('medium', 0)} medium, {sev.get('low', 0)} low.",
        ]
        if priority:
            lines.append(f"Fix first: {priority.title} ({priority.severity}) — {priority.remediation}")
        else:
            lines.append("No critical or high severity issues detected.")
        return "\n".join(lines)

    def remediate(self, finding: Finding) -> str:
        parts = [
            f"{finding.title} [{finding.severity}]",
            f"Why it matters: {finding.impact}",
            f"How to fix: {finding.remediation}",
        ]
        if finding.safer_example:
            parts.append(f"Safer example:\n{finding.safer_example}")
        return "\n".join(parts)


class _PlaceholderProvider(DeterministicProvider):
    """Stub for a hosted LLM provider.

    Wired through configuration so a real client can be added later. It never
    receives raw secrets: only the already-redacted finding payloads are passed in.
    A real implementation would build a prompt here and call the provider SDK.
    """

    available = False

    def __init__(self, name: str) -> None:
        self.name = name


def get_provider() -> AIProvider:
    settings = get_settings()
    provider = (settings.ai_provider or "none").lower()
    if provider in {"openai", "anthropic", "local"}:
        return _PlaceholderProvider(provider)
    return DeterministicProvider()
