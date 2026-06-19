from __future__ import annotations

import math
import re

_PLACEHOLDER_HINTS = (
    "example",
    "changeme",
    "change-me",
    "placeholder",
    "your_",
    "your-",
    "replace",
    "redacted",
    "dummy",
    "sample",
    "xxxx",
    "<",
    "{{",
    "todo",
)


def redact(value: str, keep_start: int = 3, keep_end: int = 2) -> str:
    """Return a masked version of a sensitive value that never leaks the secret."""
    value = value.strip().strip("'\"")
    if not value:
        return "[empty]"
    if len(value) <= keep_start + keep_end + 2:
        return "*" * len(value)
    masked = "*" * min(12, len(value) - keep_start - keep_end)
    return f"{value[:keep_start]}{masked}{value[-keep_end:]}"


def redact_context(line: str, secret: str) -> str:
    """Redact the secret inside a surrounding line so context stays safe to display."""
    line = line.strip()
    if len(line) > 160:
        line = line[:157] + "..."
    if secret and secret in line:
        line = line.replace(secret, redact(secret))
    return line


_ENV_REFERENCE_RE = re.compile(r"^\$\{?[A-Za-z0-9_]+\}?$|^op://|^vault://")


def looks_like_placeholder(value: str) -> bool:
    cleaned = value.strip().strip("'\"")
    lowered = cleaned.lower()
    if not lowered:
        return True
    if _ENV_REFERENCE_RE.match(cleaned):
        return True
    if any(hint in lowered for hint in _PLACEHOLDER_HINTS):
        return True
    if len(set(lowered)) <= 2:
        return True
    return False


def shannon_entropy(value: str) -> float:
    value = value.strip().strip("'\"")
    if not value:
        return 0.0
    counts: dict[str, int] = {}
    for char in value:
        counts[char] = counts.get(char, 0) + 1
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


_KEY_VALUE_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z0-9_.\-\[\]]+)\s*[:=]\s*(.+?)\s*$")


def split_key_value(line: str) -> tuple[str | None, str | None]:
    match = _KEY_VALUE_RE.match(line)
    if not match:
        return None, None
    return match.group(1), match.group(2).strip().strip("'\"")
