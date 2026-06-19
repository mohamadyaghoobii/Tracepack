from app.schemas import RuleInfo

RULES = [
    RuleInfo(id="secret-private-key", title="Private key material detected", category="Secrets", severity="critical"),
    RuleInfo(id="secret-aws-access-key", title="AWS access key pattern detected", category="Secrets", severity="critical"),
    RuleInfo(id="secret-env-token", title="Secret-like environment variable detected", category="Secrets", severity="high"),
    RuleInfo(id="dep-floating-version", title="Floating dependency version", category="Dependency Hygiene", severity="medium"),
    RuleInfo(id="dep-unpinned-requirement", title="Unpinned Python requirement", category="Dependency Hygiene", severity="medium"),
    RuleInfo(id="supply-remote-install", title="Remote install source detected", category="Supply Chain", severity="high"),
    RuleInfo(id="script-remote-execution", title="Remote script execution in package script", category="Supply Chain", severity="high"),
    RuleInfo(id="metadata-missing-license", title="Missing package license metadata", category="Maintainability", severity="low"),
    RuleInfo(id="sbom-empty", title="No dependency inventory detected", category="SBOM", severity="info"),
]


def list_rules() -> list[RuleInfo]:
    return RULES
