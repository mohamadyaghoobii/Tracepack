from __future__ import annotations

import json
import re

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]

from app.analysis.catalog import make_finding
from app.schemas import Finding, PackageItem, PinStatus

REMOTE_EXEC_RE = re.compile(r"(?:curl|wget|iwr|Invoke-WebRequest)\s+[^\n|]*\|\s*(?:bash|sh|zsh|python|node|powershell)", re.I)
INSTALL_HOOKS = {"preinstall", "install", "postinstall", "prepare", "prepublish"}
COMMIT_SHA_RE = re.compile(r"#[0-9a-f]{7,40}$", re.I)
FLOATING_VALUES = {"*", "latest", "x", "x.x", "x.x.x", ""}


def find_line(content: str, needle: str) -> int | None:
    needle = needle.strip().strip('"')
    if not needle:
        return None
    for index, line in enumerate(content.splitlines(), start=1):
        if needle in line:
            return index
    return None


def _npm_pin_status(spec: str) -> PinStatus:
    spec = spec.strip()
    if not spec or spec in FLOATING_VALUES:
        return "floating"
    if spec.startswith(("file:", "link:", "portal:")):
        return "local"
    if spec.startswith(("git+", "git:", "github:", "gitlab:", "bitbucket:")) or re.match(r"^[\w.-]+/[\w.-]+(#|$)", spec):
        return "git"
    if spec.startswith(("http://", "https://")):
        return "url"
    if spec.startswith(("^", "~", ">=", "<=", ">", "<", "1.x", "*")) or "||" in spec or " - " in spec or spec.endswith(".x"):
        return "ranged"
    if re.match(r"^\d+\.\d+\.\d+", spec):
        return "pinned"
    return "ranged"


def parse_package_json(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        findings.append(
            make_finding(
                "parse-error",
                input_type="package_json",
                line=getattr(exc, "lineno", None),
                target="package.json",
                description="The input looks like package.json but JSON parsing failed.",
            )
        )
        return packages
    if not isinstance(data, dict):
        return packages

    scopes = [
        ("dependencies", "runtime", False),
        ("devDependencies", "development", True),
        ("optionalDependencies", "optional", False),
        ("peerDependencies", "peer", False),
    ]
    for field, scope, is_dev in scopes:
        deps = data.get(field, {})
        if not isinstance(deps, dict):
            continue
        for name, spec in deps.items():
            spec = str(spec)
            pin = _npm_pin_status(spec)
            line = find_line(content, f'"{name}"')
            packages.append(
                PackageItem(
                    name=name,
                    version=spec if pin == "pinned" else None,
                    specifier=spec,
                    ecosystem="npm",
                    scope=scope,
                    source="package.json",
                    line=line,
                    pin_status=pin,
                    is_dev=is_dev,
                )
            )
            _flag_dependency(findings, "package_json", "npm", name, spec, pin, line)

    scripts = data.get("scripts", {})
    if isinstance(scripts, dict):
        for script_name, command in scripts.items():
            command = str(command)
            line = find_line(content, f'"{script_name}"')
            if REMOTE_EXEC_RE.search(command):
                findings.append(
                    make_finding(
                        "supply-script-remote-exec",
                        input_type="package_json",
                        ecosystem="npm",
                        line=line,
                        target=f"scripts.{script_name}",
                        evidence=command[:120],
                    )
                )
            if script_name in INSTALL_HOOKS:
                findings.append(
                    make_finding(
                        "supply-install-script",
                        input_type="package_json",
                        ecosystem="npm",
                        line=line,
                        target=f"scripts.{script_name}",
                        evidence=command[:120],
                    )
                )

    if not data.get("license"):
        findings.append(
            make_finding("metadata-missing-license", input_type="package_json", ecosystem="npm", target="license")
        )

    return packages


def _flag_dependency(
    findings: list[Finding],
    input_type: str,
    ecosystem: str,
    name: str,
    spec: str,
    pin: PinStatus,
    line: int | None,
) -> None:
    if pin == "floating":
        findings.append(
            make_finding(
                "dep-floating-version", input_type=input_type, ecosystem=ecosystem,
                package_name=name, line=line, target=name, evidence=f"{name}: {spec}",
            )
        )
    elif pin == "ranged":
        findings.append(
            make_finding(
                "dep-ranged-version", input_type=input_type, ecosystem=ecosystem,
                package_name=name, line=line, target=name, evidence=f"{name}: {spec}",
            )
        )
    elif pin == "git":
        if not COMMIT_SHA_RE.search(spec):
            findings.append(
                make_finding(
                    "supply-git-no-sha", input_type=input_type, ecosystem=ecosystem,
                    package_name=name, line=line, target=name, evidence=spec[:120],
                )
            )
    elif pin == "url":
        rule = "supply-insecure-url" if spec.startswith("http://") else "supply-url-dependency"
        findings.append(
            make_finding(
                rule, input_type=input_type, ecosystem=ecosystem,
                package_name=name, line=line, target=name, evidence=spec[:120],
            )
        )
    elif pin == "local":
        findings.append(
            make_finding(
                "supply-local-dependency", input_type=input_type, ecosystem=ecosystem,
                package_name=name, line=line, target=name, evidence=spec[:120],
            )
        )


def parse_package_lock(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        findings.append(
            make_finding(
                "parse-error", input_type="package_lock",
                line=getattr(exc, "lineno", None), target="package-lock.json",
                description="The input looks like package-lock.json but JSON parsing failed.",
            )
        )
        return packages
    entries = data.get("packages") or data.get("dependencies") or {}
    if isinstance(entries, dict):
        for path, meta in entries.items():
            if not path or not isinstance(meta, dict):
                continue
            name = path.split("node_modules/")[-1]
            version = meta.get("version")
            packages.append(
                PackageItem(
                    name=name, version=version, specifier=version, ecosystem="npm",
                    scope="locked", source="package-lock.json",
                    pin_status="pinned" if version else "missing",
                    is_dev=bool(meta.get("dev")),
                )
            )
    return packages


REQ_LINE_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]+\])?\s*(==|~=|>=|<=|!=|>|<|===)?\s*([^;#\s]+)?")


def parse_requirements(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    for index, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r") or line.startswith("--requirement"):
            continue
        if line.startswith("-e") or line.startswith("--editable"):
            findings.append(
                make_finding("supply-editable-install", input_type="requirements", ecosystem="pypi",
                             line=index, target=line[:80], evidence=line[:120])
            )
            continue
        if re.match(r"^(?:git\+|https?://)", line) or " @ " in line:
            rule = "supply-insecure-url" if line.startswith("http://") else "supply-url-dependency"
            findings.append(
                make_finding(rule, input_type="requirements", ecosystem="pypi",
                             line=index, target=line[:80], evidence=line[:120])
            )
            continue
        match = REQ_LINE_RE.match(line)
        if not match:
            continue
        name, _extras, operator, version = match.groups()
        pin: PinStatus = "pinned" if operator in {"==", "==="} and version else ("missing" if not operator else "ranged")
        packages.append(
            PackageItem(
                name=name, version=version if pin == "pinned" else None,
                specifier=f"{operator or ''}{version or ''}" or None, ecosystem="pypi",
                scope="runtime", source="requirements.txt", line=index, pin_status=pin,
            )
        )
        if pin != "pinned":
            findings.append(
                make_finding("dep-unpinned-requirement", input_type="requirements", ecosystem="pypi",
                             package_name=name, line=index, target=name, evidence=line[:120])
            )
    return packages


def parse_pyproject(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    if tomllib is None:
        return packages
    try:
        data = tomllib.loads(content)
    except Exception as exc:  # noqa: BLE001 - surfaced as a parser finding
        findings.append(
            make_finding("parse-error", input_type="pyproject", target="pyproject.toml",
                         description=f"pyproject.toml could not be parsed: {exc}")
        )
        return packages

    project_deps = (data.get("project") or {}).get("dependencies") or []
    for raw in project_deps:
        match = REQ_LINE_RE.match(str(raw).strip())
        if not match:
            continue
        name, _extras, operator, version = match.groups()
        pin: PinStatus = "pinned" if operator in {"==", "==="} and version else ("missing" if not operator else "ranged")
        packages.append(
            PackageItem(name=name, version=version if pin == "pinned" else None, specifier=str(raw),
                        ecosystem="pypi", source="pyproject.toml", line=find_line(content, name), pin_status=pin)
        )
        if pin != "pinned":
            findings.append(make_finding("dep-unpinned-requirement", input_type="pyproject", ecosystem="pypi",
                                         package_name=name, target=name, line=find_line(content, name)))

    poetry_deps = ((data.get("tool") or {}).get("poetry") or {}).get("dependencies") or {}
    for name, spec in poetry_deps.items():
        if name.lower() == "python":
            continue
        spec_str = spec if isinstance(spec, str) else str(spec.get("version", "")) if isinstance(spec, dict) else "*"
        pin = "pinned" if re.match(r"^\d+\.\d+", spec_str) else ("floating" if spec_str in FLOATING_VALUES else "ranged")
        line = find_line(content, name)
        packages.append(
            PackageItem(name=name, version=spec_str if pin == "pinned" else None, specifier=spec_str,
                        ecosystem="pypi", source="pyproject.toml", line=line, pin_status=pin)
        )
        if pin != "pinned":
            findings.append(make_finding("dep-unpinned-requirement", input_type="pyproject", ecosystem="pypi",
                                         package_name=name, target=name, line=line, evidence=f"{name}: {spec_str}"))
    return packages


def parse_pipfile(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    if tomllib is None:
        return packages
    try:
        data = tomllib.loads(content)
    except Exception as exc:  # noqa: BLE001
        findings.append(make_finding("parse-error", input_type="pipfile", target="Pipfile",
                                     description=f"Pipfile could not be parsed: {exc}"))
        return packages
    for section, is_dev in (("packages", False), ("dev-packages", True)):
        for name, spec in (data.get(section) or {}).items():
            spec_str = spec if isinstance(spec, str) else str((spec or {}).get("version", "*"))
            pin: PinStatus = "floating" if spec_str in FLOATING_VALUES else ("pinned" if spec_str.startswith("==") else "ranged")
            line = find_line(content, name)
            packages.append(
                PackageItem(name=name, version=spec_str.lstrip("=") if pin == "pinned" else None, specifier=spec_str,
                            ecosystem="pypi", scope="development" if is_dev else "runtime",
                            source="Pipfile", line=line, pin_status=pin, is_dev=is_dev)
            )
            if pin != "pinned":
                findings.append(make_finding("dep-unpinned-requirement", input_type="pipfile", ecosystem="pypi",
                                             package_name=name, target=name, line=line, evidence=f"{name}: {spec_str}"))
    return packages


def parse_sbom(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        findings.append(make_finding("parse-error", input_type="sbom_json",
                                     line=getattr(exc, "lineno", None), target="sbom.json",
                                     description="The input looks like an SBOM but JSON parsing failed."))
        return packages

    components = data.get("components")
    if isinstance(components, list):  # CycloneDX
        for component in components:
            if not isinstance(component, dict):
                continue
            name = component.get("name")
            if not name:
                continue
            version = component.get("version")
            ecosystem = _purl_ecosystem(component.get("purl"))
            packages.append(
                PackageItem(name=name, version=version, specifier=version, ecosystem=ecosystem,
                            scope="component", source="cyclonedx", pin_status="pinned" if version else "missing")
            )
            if not version:
                findings.append(make_finding("sbom-component-no-version", input_type="sbom_json",
                                             package_name=name, target=name))
        return packages

    spdx_packages = data.get("packages")
    if isinstance(spdx_packages, list):  # SPDX
        for component in spdx_packages:
            if not isinstance(component, dict):
                continue
            name = component.get("name")
            if not name:
                continue
            version = component.get("versionInfo")
            packages.append(
                PackageItem(name=name, version=version, specifier=version, ecosystem="spdx",
                            scope="component", source="spdx", pin_status="pinned" if version else "missing")
            )
            if not version:
                findings.append(make_finding("sbom-component-no-version", input_type="sbom_json",
                                             package_name=name, target=name))
    return packages


def _purl_ecosystem(purl: str | None) -> str:
    if not purl or not purl.startswith("pkg:"):
        return "sbom"
    return purl[4:].split("/", 1)[0]
