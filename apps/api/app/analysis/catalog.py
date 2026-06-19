from __future__ import annotations

from dataclasses import dataclass, field

from app.schemas import Category, Finding, RuleInfo, Severity, Status


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    category: Category
    severity: Severity
    status: Status
    description: str
    impact: str
    remediation: str
    safer_example: str | None = None
    references: tuple[str, ...] = field(default_factory=tuple)


_RULES: tuple[Rule, ...] = (
    # --- Secrets -----------------------------------------------------------
    Rule(
        "secret-private-key",
        "Private key material detected",
        "Secrets",
        "critical",
        "fail",
        "The input contains a PEM-style private key block.",
        "A leaked private key can grant attackers direct access to servers, services, or signing identities.",
        "Remove the key from version control, rotate it immediately, and store it in a managed secret vault.",
        "PRIVATE_KEY_REF=vault://team/service/signing-key",
        ("https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_password",),
    ),
    Rule(
        "secret-aws-access-key",
        "AWS access key ID detected",
        "Secrets",
        "critical",
        "fail",
        "A value matching the AWS access key ID format (AKIA/ASIA) was found.",
        "Leaked cloud credentials can lead to account takeover, data exposure, and unexpected billing.",
        "Rotate the key in IAM, prefer short-lived workload identity, and never commit static keys.",
        "AWS_ROLE_ARN=arn:aws:iam::123456789012:role/workload-role",
        ("https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html",),
    ),
    Rule(
        "secret-github-token",
        "GitHub token detected",
        "Secrets",
        "critical",
        "fail",
        "A value matching a GitHub personal access or app token format was found.",
        "GitHub tokens can expose source code, CI secrets, and allow malicious commits or releases.",
        "Revoke the token in GitHub settings, rotate it, and use OIDC or fine-grained short-lived tokens.",
        "GITHUB_TOKEN=${{ secrets.GITHUB_TOKEN }}",
        ("https://docs.github.com/authentication/keeping-your-account-and-data-secure/about-authentication-to-github",),
    ),
    Rule(
        "secret-slack-token",
        "Slack token detected",
        "Secrets",
        "high",
        "fail",
        "A value matching a Slack token format (xox*) was found.",
        "Slack tokens can be used to read messages, exfiltrate files, or impersonate apps and users.",
        "Revoke the token in the Slack app settings and store the replacement in a secret manager.",
        "SLACK_BOT_TOKEN=op://vault/slack/bot-token",
    ),
    Rule(
        "secret-jwt",
        "JWT-like token detected",
        "Secrets",
        "high",
        "fail",
        "A value with the three-segment structure of a JSON Web Token was found.",
        "JWTs often carry session or service identity and may grant access until they expire.",
        "Treat the token as compromised, rotate the signing key if needed, and avoid committing live tokens.",
        "ACCESS_TOKEN=${ACCESS_TOKEN}",
    ),
    Rule(
        "secret-cloud-key",
        "Cloud provider API key detected",
        "Secrets",
        "high",
        "fail",
        "A value matching a cloud or SaaS provider API key format was found.",
        "Provider keys can expose managed services, billing, and customer data.",
        "Rotate the key with the provider and load it from a secret manager at runtime.",
        "PROVIDER_API_KEY=vault://team/provider/api-key",
    ),
    Rule(
        "secret-db-url",
        "Connection string with embedded credentials",
        "Secrets",
        "high",
        "fail",
        "A database, cache, or broker URL contains an inline username and password.",
        "Connection strings in source control expose backing stores to anyone with repository access.",
        "Move credentials to a secret manager and assemble the connection string at runtime.",
        "DATABASE_URL=postgresql://app@db.internal:5432/app?sslmode=require",
    ),
    Rule(
        "secret-npmrc-token",
        "Registry auth token detected",
        "Secrets",
        "high",
        "fail",
        "An .npmrc-style registry auth token was found in the input.",
        "Leaked registry tokens allow publishing malicious packages or reading private packages.",
        "Rotate the registry token and inject it via CI secrets instead of committing .npmrc.",
        "//registry.npmjs.org/:_authToken=${NPM_TOKEN}",
    ),
    Rule(
        "secret-bearer-token",
        "Bearer token detected",
        "Secrets",
        "medium",
        "fail",
        "An Authorization bearer token was found in the input.",
        "Bearer tokens grant API access and are often long-lived enough to be abused.",
        "Remove the literal token and resolve it from an environment secret at request time.",
        "Authorization: Bearer ${API_TOKEN}",
    ),
    Rule(
        "secret-env-value",
        "Secret-like value assigned to sensitive key",
        "Secrets",
        "high",
        "fail",
        "A variable whose name implies a secret holds a non-placeholder value.",
        "Secrets in committed files leak through source history, logs, build artifacts, and backups.",
        "Keep only a reference in the file and load the real value from a secret manager.",
        "API_KEY=${API_KEY}",
    ),
    Rule(
        "secret-script-token",
        "Secret embedded in package script",
        "Secrets",
        "high",
        "fail",
        "A package script command contains an inline token or credential.",
        "Secrets in scripts are printed to CI logs and shared with every contributor.",
        "Reference the secret through an environment variable provided by the CI secret store.",
        '"deploy": "deploy --token $DEPLOY_TOKEN"',
    ),
    # --- Dependency hygiene -----------------------------------------------
    Rule(
        "dep-floating-version",
        "Floating dependency version",
        "Dependency Hygiene",
        "medium",
        "warn",
        "A dependency uses a wildcard or 'latest'-style version.",
        "Floating versions make builds non-reproducible and let unreviewed updates ship silently.",
        "Pin an exact version and rely on a committed lockfile for transitive resolution.",
        '"express": "4.18.3"',
    ),
    Rule(
        "dep-ranged-version",
        "Broad semver range",
        "Dependency Hygiene",
        "low",
        "warn",
        "A dependency uses a caret or tilde range that allows automatic upgrades.",
        "Broad ranges allow minor or patch upgrades to enter without an explicit review.",
        "Pin exact versions for applications; ranges are acceptable for published libraries.",
        '"lodash": "4.17.21"',
    ),
    Rule(
        "dep-unpinned-requirement",
        "Unpinned Python requirement",
        "Dependency Hygiene",
        "medium",
        "warn",
        "A Python requirement is not pinned to an exact version.",
        "Unpinned requirements drift over time and make incident reproduction harder.",
        "Pin exact versions and consider hash checking for high-assurance builds.",
        "requests==2.32.3",
    ),
    Rule(
        "dep-missing-lockfile",
        "No lockfile signal detected",
        "Dependency Hygiene",
        "low",
        "info",
        "No lockfile was provided alongside the manifest.",
        "Without a committed lockfile, transitive dependencies resolve differently across machines.",
        "Commit package-lock.json, poetry.lock, or a pinned requirements file and verify it in CI.",
        "npm ci   # uses the committed lockfile",
    ),
    # --- Supply chain ------------------------------------------------------
    Rule(
        "supply-script-remote-exec",
        "Remote code execution in script",
        "Supply Chain",
        "high",
        "fail",
        "A script downloads remote content and pipes it directly into a shell.",
        "A compromised endpoint could run arbitrary commands during install or build.",
        "Vendor the installer, verify a checksum, or replace it with a pinned package step.",
        '"setup": "node scripts/install.js"',
        ("https://blog.sandwich.com/curl-pipe-bash",),
    ),
    Rule(
        "supply-install-script",
        "Lifecycle install script present",
        "Package Scripts",
        "medium",
        "warn",
        "An install lifecycle hook (preinstall/install/postinstall) is defined.",
        "Lifecycle scripts run automatically on install and are a common supply chain entry point.",
        "Review the script, prefer --ignore-scripts in CI, and avoid network calls during install.",
        '"postinstall": "node ./scripts/patch.js"',
    ),
    Rule(
        "supply-git-no-sha",
        "Git dependency without commit pin",
        "Supply Chain",
        "high",
        "fail",
        "A dependency points at a git branch or tag rather than an immutable commit.",
        "Branch references can change after review, allowing unexpected code into builds.",
        "Pin git dependencies to a full commit SHA.",
        '"tool": "git+https://github.com/org/tool.git#a1b2c3d4e5f6a7b8c9d0"',
    ),
    Rule(
        "supply-insecure-url",
        "Insecure (HTTP) dependency source",
        "Supply Chain",
        "high",
        "fail",
        "A dependency is fetched over plain HTTP.",
        "HTTP sources can be tampered with in transit by a network attacker.",
        "Use HTTPS sources and verify integrity hashes where supported.",
        "https://files.example.com/pkg-1.2.3.tgz",
    ),
    Rule(
        "supply-url-dependency",
        "URL or archive dependency",
        "Supply Chain",
        "medium",
        "warn",
        "A dependency is installed from a direct URL or archive rather than a registry.",
        "URL dependencies bypass registry governance and may change or disappear.",
        "Publish to a trusted registry and pin the version, or vendor and hash the archive.",
        "package-name==1.2.3",
    ),
    Rule(
        "supply-editable-install",
        "Editable install in requirements",
        "Supply Chain",
        "low",
        "warn",
        "A requirement uses an editable (-e) install.",
        "Editable installs reference mutable local or remote sources and are not reproducible.",
        "Use editable installs only for local development, never in production requirements.",
        "package-name==1.2.3",
    ),
    Rule(
        "supply-local-dependency",
        "Local file or link dependency",
        "Supply Chain",
        "medium",
        "warn",
        "A dependency resolves to a local file, link, or path.",
        "Local dependencies are not reproducible outside the original developer machine.",
        "Publish the package or vendor it into the repository with a pinned version.",
        '"shared": "1.4.0"',
    ),
    # --- SBOM --------------------------------------------------------------
    Rule(
        "sbom-empty",
        "No dependency inventory detected",
        "SBOM",
        "info",
        "info",
        "No supported dependency manifest was found in the input.",
        "The inventory view stays empty until a manifest or SBOM is provided.",
        "Provide package.json, requirements.txt, pyproject.toml, or a CycloneDX/SPDX document.",
        "express==4.18.3",
    ),
    Rule(
        "sbom-component-no-version",
        "SBOM component without version",
        "SBOM",
        "low",
        "warn",
        "A component in the SBOM is missing a version.",
        "Components without versions cannot be matched against advisories or policy.",
        "Ensure the build emits a version for every component.",
        '{"name": "left-pad", "version": "1.3.0"}',
    ),
    Rule(
        "sbom-recommendation",
        "Generate a signed SBOM",
        "SBOM",
        "info",
        "info",
        "No SBOM document was provided for this project.",
        "An SBOM is increasingly required for supply chain transparency and incident response.",
        "Generate a CycloneDX or SPDX SBOM in CI and attach it to release artifacts.",
        "syft packages dir:. -o cyclonedx-json",
        ("https://cyclonedx.org/", "https://spdx.dev/"),
    ),
    # --- License & metadata ------------------------------------------------
    Rule(
        "metadata-missing-license",
        "Missing license metadata",
        "License & Metadata",
        "low",
        "warn",
        "The manifest does not declare a license.",
        "License governance and SBOM accuracy are harder without explicit metadata.",
        "Add a license field that matches the project license.",
        '"license": "MIT"',
    ),
    # --- Configuration -----------------------------------------------------
    Rule(
        "config-env-committed",
        "Environment file with live values",
        "Configuration",
        "medium",
        "warn",
        "The input is an environment file containing non-placeholder values.",
        "Committed .env files routinely leak credentials and environment topology.",
        "Commit a .env.example with placeholders and keep the real .env out of version control.",
        "DATABASE_URL=postgresql://app@localhost:5432/app",
    ),
    # --- Parser ------------------------------------------------------------
    Rule(
        "parse-error",
        "Input could not be parsed",
        "Parser",
        "high",
        "fail",
        "The input matched a known format but failed to parse.",
        "The dependency inventory and rule checks may be incomplete.",
        "Validate the file syntax and run the review again.",
        '{"name": "service", "dependencies": {"express": "4.18.3"}}',
    ),
)

RULES_BY_ID: dict[str, Rule] = {rule.id: rule for rule in _RULES}


def list_rules() -> list[RuleInfo]:
    return [
        RuleInfo(
            id=rule.id,
            title=rule.title,
            category=rule.category,
            severity=rule.severity,
            description=rule.description,
        )
        for rule in _RULES
        if rule.id != "parse-error"
    ]


def rule_count() -> int:
    return len([rule for rule in _RULES if rule.id != "parse-error"])


def make_finding(rule_id: str, **overrides) -> Finding:
    rule = RULES_BY_ID[rule_id]
    payload = {
        "id": rule.id,
        "title": rule.title,
        "severity": rule.severity,
        "status": rule.status,
        "category": rule.category,
        "description": rule.description,
        "impact": rule.impact,
        "remediation": rule.remediation,
        "safer_example": rule.safer_example,
        "references": list(rule.references),
    }
    payload.update({key: value for key, value in overrides.items() if value is not None})
    return Finding(**payload)
