from __future__ import annotations

import json

from app.analysis.redaction import split_key_value
from app.analysis.secrets import SECRET_NAME_RE


def detect_type(content: str, requested: str) -> str:
    if requested and requested != "auto":
        return requested
    stripped = content.strip()

    if stripped.startswith("{") or stripped.startswith("["):
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict):
            if data.get("bomFormat") == "CycloneDX" or "components" in data or "spdxVersion" in data:
                return "sbom_json"
            if "lockfileVersion" in data or ("packages" in data and "name" in data):
                return "package_lock"
            if any(key in data for key in ("dependencies", "devDependencies", "scripts", "peerDependencies")):
                return "package_json"

    lowered = content.lower()
    if "[tool.poetry" in lowered or "[project]" in lowered or "[build-system]" in lowered:
        return "pyproject"
    if "[[source]]" in lowered and ("[packages]" in lowered or "[dev-packages]" in lowered):
        return "pipfile"
    if "_authtoken" in lowered or "//registry." in lowered:
        return "npmrc"

    kv_lines = 0
    secret_lines = 0
    for line in content.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        key, value = split_key_value(line)
        if key and value is not None:
            kv_lines += 1
            if SECRET_NAME_RE.search(key):
                secret_lines += 1
    if kv_lines and (secret_lines or "=" in content) and not _looks_like_requirements(content):
        if secret_lines or kv_lines >= 3:
            return "env"

    if _looks_like_requirements(content):
        return "requirements"
    return "generic"


def _looks_like_requirements(content: str) -> bool:
    hits = 0
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("-e", "-r", "git+", "http")):
            hits += 1
            continue
        if any(op in line for op in ("==", ">=", "<=", "~=", "!=")) and "=" not in line.split("==")[0].rstrip("=<>~!"):
            hits += 1
        elif "/" not in line and " " not in line and "=" not in line and line[:1].isalpha():
            hits += 1
    return hits >= 1
