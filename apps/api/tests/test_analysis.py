import pytest

from app.analysis import parsers
from app.analysis.detect import detect_type
from app.analysis.redaction import looks_like_placeholder, redact, shannon_entropy, split_key_value
from app.analysis.scoring import grade_for, score_findings
from app.analysis.secrets import scan_secrets
from app.schemas import Finding


# --- redaction ---------------------------------------------------------------

def test_redact_masks_middle_and_keeps_short_secret_hidden():
    assert redact("AKIAIOSFODNN7EXAMPLE").startswith("AKI")
    assert "IOSFODNN7" not in redact("AKIAIOSFODNN7EXAMPLE")
    assert redact("abcd") == "****"


def test_placeholder_detection():
    assert looks_like_placeholder("${API_TOKEN}")
    assert looks_like_placeholder("your-key-here")
    assert looks_like_placeholder("vault://team/key")
    assert not looks_like_placeholder("d8f3a9c1b7e24f60aa12")


def test_split_key_value_handles_export_and_colon():
    assert split_key_value("export API_KEY=abc123") == ("API_KEY", "abc123")
    assert split_key_value("token: value") == ("token", "value")


def test_entropy_orders_random_above_repeated():
    assert shannon_entropy("aaaaaaaa") < shannon_entropy("a8Fk2Lp9Qz")


# --- secret detection --------------------------------------------------------

@pytest.mark.parametrize(
    "content,expected_type",
    [
        ("GITHUB_TOKEN=ghp_000000000000000000000000000000DEMO00", "GitHub token"),
        ("SLACK=xoxb-EXAMPLE-EXAMPLE-demoSlackTokenValue", "Slack token"),
        ("DATABASE_URL=postgresql://u:p@host:5432/db", "Connection string credential"),
    ],
)
def test_scan_secrets_identifies_types(content, expected_type):
    _, matches = scan_secrets(content, "env")
    assert any(match.type == expected_type for match in matches)


def test_scan_secrets_never_leaks_full_value():
    secret = "ghp_000000000000000000000000000000DEMO00"
    findings, matches = scan_secrets(f"GH_TOKEN={secret}", "env")
    assert matches
    for match in matches:
        assert secret not in match.redacted_value
        assert secret not in (match.context or "")


def test_placeholder_value_is_not_flagged():
    findings, matches = scan_secrets("API_TOKEN=${API_TOKEN}", "env")
    assert not matches


# --- parsers -----------------------------------------------------------------

def test_package_json_pin_status_classification():
    findings: list[Finding] = []
    content = '{"dependencies":{"a":"1.2.3","b":"^1.0.0","c":"*","d":"git+https://x/y.git#main","e":"file:../e"}}'
    packages = parsers.parse_package_json(content, findings)
    pins = {p.name: p.pin_status for p in packages}
    assert pins == {"a": "pinned", "b": "ranged", "c": "floating", "d": "git", "e": "local"}


def test_requirements_pinning_and_editable():
    findings: list[Finding] = []
    content = "flask==3.0.0\nrequests>=2\n-e git+https://x/y.git#egg=y"
    packages = parsers.parse_requirements(content, findings)
    assert {p.name for p in packages} == {"flask", "requests"}
    ids = {f.id for f in findings}
    assert "dep-unpinned-requirement" in ids
    assert "supply-editable-install" in ids


def test_sbom_extracts_components_and_flags_missing_version():
    findings: list[Finding] = []
    content = '{"bomFormat":"CycloneDX","components":[{"name":"express","version":"4.18.3","purl":"pkg:npm/express@4.18.3"},{"name":"x"}]}'
    packages = parsers.parse_sbom(content, findings)
    assert {p.name for p in packages} == {"express", "x"}
    assert any(p.ecosystem == "npm" for p in packages)
    assert any(f.id == "sbom-component-no-version" for f in findings)


# --- detection ---------------------------------------------------------------

@pytest.mark.parametrize(
    "content,expected",
    [
        ('{"dependencies":{"a":"1.0.0"}}', "package_json"),
        ('{"bomFormat":"CycloneDX","components":[]}', "sbom_json"),
        ('{"lockfileVersion":3,"packages":{},"name":"x"}', "package_lock"),
        ("flask==1.0.0\nrequests==2.0.0", "requirements"),
        ("API_KEY=abc\nDB_PASSWORD=xyz\nSECRET=123", "env"),
    ],
)
def test_detect_type(content, expected):
    assert detect_type(content, "auto") == expected


# --- scoring -----------------------------------------------------------------

def test_score_subtracts_by_severity_and_confidence():
    findings = [
        Finding(id="x", title="t", severity="critical", status="fail", category="Secrets",
                description="d", impact="i", remediation="r", confidence=1.0),
    ]
    score, grade, breakdown = score_findings(findings)
    assert score == 68
    assert grade == "C"
    assert breakdown[0].points == 32


def test_info_findings_do_not_reduce_score():
    findings = [
        Finding(id="x", title="t", severity="info", status="info", category="SBOM",
                description="d", impact="i", remediation="r", confidence=1.0),
    ]
    score, grade, _ = score_findings(findings)
    assert score == 100
    assert grade == "A"


def test_grade_boundaries():
    assert grade_for(90) == "A"
    assert grade_for(74) == "C"
    assert grade_for(0) == "F"
