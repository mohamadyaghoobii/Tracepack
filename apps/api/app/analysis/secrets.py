from __future__ import annotations

import re
from dataclasses import dataclass

from app.analysis.catalog import make_finding
from app.analysis.redaction import (
    looks_like_placeholder,
    redact,
    redact_context,
    shannon_entropy,
    split_key_value,
)
from app.schemas import Finding, SecretMatch


@dataclass(frozen=True)
class SecretPattern:
    rule_id: str
    type: str
    regex: re.Pattern[str]
    confidence: float


PATTERNS: tuple[SecretPattern, ...] = (
    SecretPattern("secret-private-key", "Private key", re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"), 0.98),
    SecretPattern("secret-aws-access-key", "AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), 0.92),
    SecretPattern("secret-github-token", "GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b"), 0.95),
    SecretPattern("secret-github-token", "GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b"), 0.95),
    SecretPattern("secret-slack-token", "Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), 0.9),
    SecretPattern("secret-cloud-key", "Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"), 0.9),
    SecretPattern("secret-cloud-key", "Stripe secret key", re.compile(r"\bsk_(?:live|test)_[0-9A-Za-z]{24,}\b"), 0.92),
    SecretPattern("secret-npmrc-token", "npm token", re.compile(r"\bnpm_[A-Za-z0-9]{36}\b"), 0.9),
    SecretPattern("secret-npmrc-token", "Registry auth token", re.compile(r"_authToken\s*=\s*\S+"), 0.85),
    SecretPattern("secret-jwt", "JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"), 0.85),
    SecretPattern("secret-bearer-token", "Bearer token", re.compile(r"[Bb]earer\s+[A-Za-z0-9._\-]{20,}"), 0.7),
)

DB_URL_RE = re.compile(
    r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|rediss|amqp|amqps)://[^:/\s]+:[^@/\s]+@[^\s\"']+",
    re.I,
)

SECRET_NAME_RE = re.compile(
    r"(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|secret[_-]?key|"
    r"private[_-]?key|client[_-]?secret|auth[_-]?token|credential)",
    re.I,
)

SCRIPT_KEYS = {"scripts"}


def _evidence(line: str, value: str) -> str:
    return redact_context(line, value)


def scan_secrets(content: str, input_type: str) -> tuple[list[Finding], list[SecretMatch]]:
    findings: list[Finding] = []
    matches: list[SecretMatch] = []
    seen: set[tuple[str, int]] = set()

    for index, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.rstrip()
        if not line.strip():
            continue
        key, value = split_key_value(line)

        for pattern in PATTERNS:
            found = pattern.regex.search(line)
            if not found:
                continue
            secret = found.group(0)
            dedupe = (pattern.rule_id, index)
            if dedupe in seen:
                continue
            seen.add(dedupe)
            redacted = redact(secret)
            matches.append(
                SecretMatch(
                    type=pattern.type,
                    key=key,
                    line=index,
                    redacted_value=redacted,
                    context=_evidence(line, secret),
                    confidence=pattern.confidence,
                )
            )
            findings.append(
                make_finding(
                    pattern.rule_id,
                    input_type=input_type,
                    line=index,
                    target=key or pattern.type,
                    evidence=f"{pattern.type}: {redacted}",
                    confidence=pattern.confidence,
                )
            )

        db_match = DB_URL_RE.search(line)
        if db_match and ("secret-db-url", index) not in seen:
            seen.add(("secret-db-url", index))
            secret = db_match.group(0)
            redacted = re.sub(r"://([^:/\s]+):([^@/\s]+)@", r"://\1:****@", secret)
            matches.append(
                SecretMatch(
                    type="Connection string credential",
                    key=key,
                    line=index,
                    redacted_value=redacted,
                    context=redact_context(line, secret.split("@", 1)[0].split(":")[-1]),
                    confidence=0.9,
                )
            )
            findings.append(
                make_finding(
                    "secret-db-url",
                    input_type=input_type,
                    line=index,
                    target=key or "connection string",
                    evidence=redacted,
                    confidence=0.9,
                )
            )

        if key and value and SECRET_NAME_RE.search(key) and ("secret-env-value", index) not in seen:
            already_specific = any(p.regex.search(line) for p in PATTERNS) or DB_URL_RE.search(line)
            if already_specific:
                continue
            placeholder = looks_like_placeholder(value)
            entropy = shannon_entropy(value)
            confidence = 0.78
            if placeholder:
                confidence = 0.4
            elif entropy >= 3.5 and len(value) >= 12:
                confidence = 0.85
            if confidence < 0.5:
                continue
            seen.add(("secret-env-value", index))
            redacted = redact(value)
            matches.append(
                SecretMatch(
                    type="Sensitive variable",
                    key=key,
                    line=index,
                    redacted_value=redacted,
                    context=_evidence(line, value),
                    confidence=confidence,
                )
            )
            findings.append(
                make_finding(
                    "secret-env-value",
                    input_type=input_type,
                    line=index,
                    target=key,
                    evidence=f"{key}={redacted}",
                    confidence=confidence,
                    description=f"The variable '{key}' holds a value that looks like a live secret.",
                )
            )

    return findings, matches
