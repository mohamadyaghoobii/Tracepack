import json
import re
from collections import Counter
from app.schemas import AnalyzeRequest, AnalyzeResponse, Finding, PackageItem

SECRET_NAME_RE = re.compile(r"(password|passwd|pwd|token|secret|api[_-]?key|access[_-]?key|private[_-]?key|client[_-]?secret)", re.I)
AWS_KEY_RE = re.compile(r"AKIA[0-9A-Z]{16}")
PRIVATE_KEY_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
REMOTE_EXEC_RE = re.compile(r"(curl|wget)\s+[^|\n]+\|\s*(bash|sh)", re.I)
REMOTE_PACKAGE_RE = re.compile(r"^(git\+|https?://)", re.I)
FLOATING_VERSION_VALUES = {"*", "latest", "x", "X"}
SEVERITY_WEIGHT = {"critical": 30, "high": 18, "medium": 9, "low": 3, "info": 0}


def detect_type(content: str, requested: str) -> str:
    if requested != "auto":
        return requested
    stripped = content.strip()
    if stripped.startswith("{"):
        try:
            data = json.loads(stripped)
            if isinstance(data, dict) and ("dependencies" in data or "devDependencies" in data or "scripts" in data):
                return "package_json"
        except json.JSONDecodeError:
            pass
    if "[tool.poetry" in content or "[project]" in content:
        return "pyproject"
    if "=" in content and any(SECRET_NAME_RE.search(line.split("=", 1)[0]) for line in content.splitlines() if "=" in line):
        return "env"
    if any(line.strip() and not line.strip().startswith(("{", "[")) for line in content.splitlines()):
        return "requirements"
    return "mixed"


def add_finding(findings: list[Finding], **kwargs) -> None:
    findings.append(Finding(**kwargs))


def parse_package_json(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        add_finding(
            findings,
            id="parse-package-json",
            title="package.json could not be parsed",
            severity="high",
            status="fail",
            category="Parser",
            line=getattr(exc, "lineno", None),
            target="package.json",
            description="The input looks like package.json, but JSON parsing failed.",
            impact="The dependency inventory and script review may be incomplete.",
            remediation="Validate the JSON syntax and run the analysis again.",
            safer_example='{"name":"service","dependencies":{"express":"4.18.3"}}',
            confidence=0.95,
        )
        return packages

    for scope_name, scope in [("dependencies", "runtime"), ("devDependencies", "development"), ("optionalDependencies", "optional")]:
        deps = data.get(scope_name, {})
        if isinstance(deps, dict):
            for name, version in deps.items():
                packages.append(PackageItem(name=name, version=str(version), ecosystem="npm", scope=scope))
                if str(version).strip() in FLOATING_VERSION_VALUES or str(version).startswith(("^", "~", ">=", ">", "<")):
                    add_finding(
                        findings,
                        id="dep-floating-version",
                        title="Floating dependency version",
                        severity="medium",
                        status="warn",
                        category="Dependency Hygiene",
                        target=name,
                        description=f"Dependency {name} uses a floating or broad version constraint: {version}.",
                        impact="Builds may become non-reproducible and dependency updates may enter without review.",
                        remediation="Pin dependency versions and use a lockfile in CI.",
                        safer_example=f'"{name}": "1.2.3"',
                        confidence=0.82,
                    )

    scripts = data.get("scripts", {})
    if isinstance(scripts, dict):
        for script_name, command in scripts.items():
            if REMOTE_EXEC_RE.search(str(command)):
                add_finding(
                    findings,
                    id="script-remote-execution",
                    title="Remote script execution in package script",
                    severity="high",
                    status="fail",
                    category="Supply Chain",
                    target=f"scripts.{script_name}",
                    description="A package script downloads remote content and pipes it directly to a shell.",
                    impact="A compromised remote endpoint could execute arbitrary commands during install or build.",
                    remediation="Vendor the installer, verify checksums, or replace it with a pinned package manager step.",
                    safer_example="node scripts/install.js",
                    confidence=0.9,
                )

    if not data.get("license"):
        add_finding(
            findings,
            id="metadata-missing-license",
            title="Missing license metadata",
            severity="low",
            status="warn",
            category="Maintainability",
            target="license",
            description="The package manifest does not declare a license.",
            impact="License review and SBOM governance are harder without explicit metadata.",
            remediation="Add a license field that matches the project license.",
            safer_example='"license": "MIT"',
            confidence=0.78,
        )

    return packages


def parse_requirements(content: str, findings: list[Finding]) -> list[PackageItem]:
    packages: list[PackageItem] = []
    for index, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if REMOTE_PACKAGE_RE.search(line):
            add_finding(
                findings,
                id="supply-remote-install",
                title="Remote install source detected",
                severity="high",
                status="fail",
                category="Supply Chain",
                line=index,
                target=line[:80],
                description="A Python requirement installs directly from a remote URL or git source.",
                impact="Remote package sources can change or disappear and may bypass normal package governance.",
                remediation="Use a trusted package index, pin to immutable references, and verify hashes.",
                safer_example="package-name==1.2.3 --hash=sha256:<expected-hash>",
                confidence=0.88,
            )
            continue
        match = re.match(r"^([A-Za-z0-9_.-]+)\s*(==|~=|>=|<=|>|<)?\s*([^;\s]+)?", line)
        if not match:
            continue
        name, operator, version = match.groups()
        packages.append(PackageItem(name=name, version=version, ecosystem="pypi", scope="runtime"))
        if operator != "==" or not version:
            add_finding(
                findings,
                id="dep-unpinned-requirement",
                title="Unpinned Python requirement",
                severity="medium",
                status="warn",
                category="Dependency Hygiene",
                line=index,
                target=name,
                description=f"Requirement {name} is not pinned to an exact version.",
                impact="Builds can drift over time and dependency updates may enter without review.",
                remediation="Pin exact versions and consider hash checking for high assurance builds.",
                safer_example=f"{name}==1.2.3",
                confidence=0.84,
            )
    return packages


def scan_secrets(content: str, findings: list[Finding]) -> int:
    count = 0
    for index, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.strip()
        key = line.split("=", 1)[0] if "=" in line else line
        if PRIVATE_KEY_RE.search(line):
            count += 1
            add_finding(
                findings,
                id="secret-private-key",
                title="Private key material detected",
                severity="critical",
                status="fail",
                category="Secrets",
                line=index,
                target="private key",
                description="The input contains text that looks like private key material.",
                impact="Committed private keys can allow unauthorized access to infrastructure or services.",
                remediation="Remove the key, rotate it, and store secrets in a managed secret vault.",
                safer_example="PRIVATE_KEY_REF=vault://team/service/private-key",
                confidence=0.98,
            )
        if AWS_KEY_RE.search(line):
            count += 1
            add_finding(
                findings,
                id="secret-aws-access-key",
                title="AWS access key pattern detected",
                severity="critical",
                status="fail",
                category="Secrets",
                line=index,
                target="AWS access key",
                description="The input contains a value matching an AWS access key ID pattern.",
                impact="Leaked cloud credentials can lead to account compromise, data exposure, and unexpected cost.",
                remediation="Rotate the credential immediately and use short-lived workload identity where possible.",
                safer_example="AWS_ROLE_ARN=arn:aws:iam::123456789012:role/workload-role",
                confidence=0.95,
            )
        if "=" in line and SECRET_NAME_RE.search(key) and len(line.split("=", 1)[1].strip()) > 3:
            count += 1
            add_finding(
                findings,
                id="secret-env-token",
                title="Secret-like environment variable detected",
                severity="high",
                status="fail",
                category="Secrets",
                line=index,
                target=key,
                description=f"The variable {key} looks like it may contain a secret value.",
                impact="Secrets in committed files can leak through source control, logs, artifacts, and backups.",
                remediation="Move the value to a secret manager and keep only a reference in code.",
                safer_example=f"{key}=vault://path/to/secret",
                confidence=0.78,
            )
    return count


def severity_counts(findings: list[Finding]) -> dict[str, int]:
    counts = Counter(f.severity for f in findings)
    return {key: counts.get(key, 0) for key in ["critical", "high", "medium", "low", "info"]}


def category_counts(findings: list[Finding]) -> dict[str, int]:
    counts = Counter(f.category for f in findings)
    return dict(sorted(counts.items()))


def score_result(findings: list[Finding]) -> tuple[int, str]:
    score = 100
    for finding in findings:
        score -= int(SEVERITY_WEIGHT[finding.severity] * finding.confidence)
    score = max(0, score)
    if score >= 90:
        grade = "A"
    elif score >= 75:
        grade = "B"
    elif score >= 60:
        grade = "C"
    elif score >= 40:
        grade = "D"
    else:
        grade = "F"
    return score, grade


def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    input_type = detect_type(request.content, request.input_type)
    findings: list[Finding] = []
    packages: list[PackageItem] = []
    secret_count = scan_secrets(request.content, findings)

    if input_type == "package_json":
        packages.extend(parse_package_json(request.content, findings))
    elif input_type == "requirements":
        packages.extend(parse_requirements(request.content, findings))
    elif input_type == "mixed":
        packages.extend(parse_requirements(request.content, findings))
        if request.content.strip().startswith("{"):
            packages.extend(parse_package_json(request.content, findings))

    if not packages and input_type not in {"env"}:
        add_finding(
            findings,
            id="sbom-empty",
            title="No dependency inventory detected",
            severity="info",
            status="info",
            category="SBOM",
            target="input",
            description="Tracepack did not detect a supported dependency manifest in the input.",
            impact="The SBOM view will be empty until a package manifest or requirements file is provided.",
            remediation="Provide package.json, requirements.txt, pyproject.toml, or another supported manifest.",
            safer_example="express==4.18.3",
            confidence=0.7,
        )

    score, grade = score_result(findings)
    next_steps = [
        "Rotate and remove any committed secret-like values.",
        "Pin dependency versions and review lockfiles in CI.",
        "Generate a signed SBOM during build and attach it to release artifacts.",
    ]
    return AnalyzeResponse(
        score=score,
        grade=grade,
        summary=f"Analyzed {len(packages)} packages and found {len(findings)} review items.",
        input_type=input_type,
        package_count=len(packages),
        secret_signal_count=secret_count,
        severity_counts=severity_counts(findings),
        category_counts=category_counts(findings),
        packages=packages,
        findings=findings,
        recommended_next_steps=next_steps,
        ai_available=False,
    )
