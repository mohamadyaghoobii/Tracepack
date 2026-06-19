# Tracepack

**Secret, SBOM, and dependency inventory review for DevOps, Platform, SRE, AppSec, and DevSecOps teams.**

Tracepack reviews dependency files, environment files, package manifests, and lightweight SBOMs *before* they reach CI/CD or production. It flags secret-like values, dependency drift, risky package scripts, unpinned and floating versions, insecure install sources, and supply chain hygiene problems — then returns clear findings, severity, remediation, safer examples, a dependency inventory, and a transparent risk score.

![Tracepack dashboard](docs/images/tracepack-dashboard.svg)

Tracepack is the secrets/SBOM/dependency module of a larger DevOps and DevSecOps platform. It runs as a standalone product and exposes a stable JSON contract so it can later be ingested by OpsDeck.

---

## Table of contents

- [What Tracepack does](#what-tracepack-does)
- [What it detects](#what-it-detects)
- [Architecture](#architecture)
- [Repository structure](#repository-structure)
- [Quick start with Docker Compose](#quick-start-with-docker-compose)
- [Manual setup](#manual-setup)
- [API](#api)
- [Rule categories](#rule-categories)
- [Scoring model](#scoring-model)
- [Secret redaction policy](#secret-redaction-policy)
- [AI features (optional)](#ai-features-optional)
- [Testing](#testing)
- [Integration with OpsDeck](#integration-with-opsdeck)
- [Roadmap](#roadmap)
- [Security notes](#security-notes)
- [Contributing](#contributing)

---

## What Tracepack does

Most teams discover leaked tokens or dependency drift *after* a pull request has already landed. Tracepack sits earlier in the workflow — during local review, in CI, or as a future OpsDeck run.

It accepts raw file text, auto-detects the format, builds a dependency inventory, scans for secrets, evaluates a rule catalog, and returns a scored, redacted, structured result. Everything is deterministic and runs locally; no data leaves the process unless you explicitly enable an AI provider.

Supported inputs:

| Input | Type id | Notes |
| --- | --- | --- |
| `package.json` | `package_json` | dependencies, scripts, license, lifecycle hooks |
| `package-lock.json` | `package_lock` | locked inventory signal |
| `requirements.txt` | `requirements` | pins, editable installs, URL/VCS sources |
| `pyproject.toml` | `pyproject` | PEP 621 and Poetry dependencies |
| `Pipfile` | `pipfile` | packages and dev-packages |
| `.env` / key=value | `env` | secret scanning |
| `.npmrc` | `npmrc` | registry auth tokens |
| CycloneDX / SPDX JSON | `sbom_json` | component inventory |
| any text | `generic` | secret scanning |

## What it detects

**Secrets** — API keys, generic and bearer tokens, JWTs, AWS access key IDs, private key blocks, GitHub tokens, Slack tokens, Google/Stripe-style provider keys, npm/registry auth tokens, and credentials embedded in Postgres/MySQL/Mongo/Redis connection strings. Sensitive variable names (`password`, `token`, `secret`, `api_key`, `client_secret`, …) are checked with placeholder- and entropy-aware confidence scoring to reduce false positives.

**Dependency hygiene** — floating (`latest`, `*`) versions, broad semver ranges, unpinned Python requirements, and missing-lockfile signals.

**Supply chain** — `curl | bash`-style remote execution in scripts, install lifecycle hooks (`preinstall`/`postinstall`), git dependencies without a commit SHA, insecure HTTP sources, URL/archive dependencies, editable installs, and local file/link dependencies.

**SBOM, license & metadata** — CycloneDX/SPDX component extraction, components missing versions, missing license metadata, and a signed-SBOM recommendation.

> Tracepack does **not** ship a vulnerability database. Matching dependencies against advisory data (OSV, GHSA) is on the [roadmap](#roadmap) as an optional integration and is never implied by the current findings.

## Architecture

![Tracepack architecture](docs/images/tracepack-architecture.svg)

The analysis pipeline is deterministic: detect input type → parse into an inventory → run secret detectors and rule checks (with redaction) → score → emit a stable JSON document.

![Analysis workflow](docs/images/tracepack-flow.svg)

## Repository structure

```text
apps/
  api/                     FastAPI service
    app/
      analysis/            detection, parsers, secret detectors, rules catalog, scoring, engine
      ai/                  optional AI provider abstraction (off by default)
      api/                 HTTP routes
      core/                settings
      services/            rule + example catalogs
      schemas.py           pydantic request/response contract
    tests/                 endpoint + analyzer unit tests
  web/                     Next.js dashboard
    app/                   routes, layout, design system
    components/            dashboard, editor, findings, inventory, breakdowns
    lib/                   API client + UI helpers
    e2e/                   Playwright tests
docs/images/               local SVG assets
examples/                  safe demo inputs
docker-compose.yml
```

## Quick start with Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- Web UI: <http://localhost:3000>
- API: <http://localhost:8000>
- API docs: <http://localhost:8000/docs>

## Manual setup

**Backend**

```bash
cd apps/api
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd apps/web
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_BASE_URL` if the API is not on `http://localhost:8000`.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | liveness probe |
| `GET` | `/ready` | readiness + version + `ai_enabled` |
| `GET` | `/api/rules` | rule catalog |
| `GET` | `/api/examples` | demo inputs |
| `POST` | `/api/analyze` | run an analysis |
| `POST` | `/api/ai/summarize` | risk summary (optional AI layer) |
| `POST` | `/api/ai/remediate` | per-finding remediation (optional AI layer) |

`POST /api/analyze` accepts `content`, and optional `input_type`, `project_name`, `ecosystem`, `environment`, `strict_mode`, and `enabled_categories`.

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "content": "{\"dependencies\":{\"express\":\"latest\"},\"scripts\":{\"postinstall\":\"curl x | bash\"}}",
    "input_type": "auto"
  }'
```

The response includes `score`, `grade`, `summary`, `score_explanation`, `input_type`, `ecosystems_detected`, `inventory`, `packages`, `secret_findings`, `findings`, `severity_counts`, `category_counts`, `checks_passed`/`checks_failed`, and `recommended_next_steps` — under a stable `schema_version`.

## Rule categories

`Secrets` · `Dependency Hygiene` · `Supply Chain` · `Package Scripts` · `SBOM` · `License & Metadata` · `Configuration` · `Maintainability`

Every finding carries: `id`, `title`, `severity`, `status`, `category`, `input_type`, `ecosystem`, `package_name`, `line`, `target`, redacted `evidence`, `description`, `impact`, `remediation`, `safer_example`, `confidence`, and `references`.

Severities: `critical` · `high` · `medium` · `low` · `info`. Statuses: `fail` · `warn` · `pass` · `info`.

## Scoring model

Every analysis starts at **100** and subtracts `severity weight × confidence` for each `fail`/`warn` finding:

```text
critical  32   high  18   medium  9   low  3   info  0
```

The score is clamped to `0–100` and mapped to a grade:

```text
A  90+      B  75–89      C  60–74      D  40–59      F  < 40
```

`score_explanation` returns the exact point deduction per rule, so the score is fully auditable. `strict_mode` promotes medium warnings to failures for stricter gates.

## Secret redaction policy

Tracepack never echoes a full secret. The middle of every detected value is masked (`AKI************LE`) and credentials inside URLs become `****`. Only redacted evidence and safe surrounding context appear in findings, logs, and API responses — and that is the only data passed to an AI provider if one is enabled. Detection is placeholder- and entropy-aware, so references like `${API_TOKEN}` and `vault://…` are not flagged.

## AI features (optional)

AI is **disabled by default** (`AI_PROVIDER=none`) and the deterministic analyzer is fully functional without it. The AI layer is a provider abstraction (`app/ai/provider.py`) with a deterministic local provider and stubs for hosted providers. When enabled, it can produce a plain-language risk summary and per-finding remediation guidance from **already-redacted** findings — no raw secrets are ever sent. No API keys are stored in this repository.

## Testing

**Backend**

```bash
cd apps/api
pip install -r requirements.txt
pytest
```

Covers endpoints, the analysis engine, parsers, secret detection, redaction, and scoring.

**Frontend**

```bash
cd apps/web
npm run lint
npm run typecheck
npm run build
```

**End-to-end (Playwright)**

```bash
cd apps/web
npx playwright install --with-deps chromium
# in one terminal, start the API:  (cd ../api && uvicorn app.main:app --port 8000)
npm run test:e2e
```

The E2E suite loads the risky `package.json` sample, runs a review, and asserts the score, findings, severity breakdown, and remediation appear; it then confirms the hardened sample produces fewer findings, the risky `.env` surfaces redacted secret findings, and `requirements.txt` surfaces dependency-hygiene findings. Playwright starts the web dev server automatically; the API must be running on port 8000. Selenium is a possible alternative but Playwright is the supported path.

## Integration with OpsDeck

Tracepack is a standalone tool first and an OpsDeck connector later. The contract is intentionally simple:

- Each analysis is a stable JSON document (`schema_version`) — a "run".
- `findings` and `inventory` have stable schemas suitable for normalization.
- OpsDeck can `POST` content, store the result as a run, and attach the inventory as project evidence.
- A future webhook/connector can push runs without changing the response shape.

No OpsDeck-specific code lives in this repository.

## Roadmap

- Optional vulnerability enrichment via OSV / GHSA (clearly separated from deterministic findings)
- SARIF and CycloneDX export
- Pre-commit hook and GitHub/GitLab PR review comments (a "merge risk" summary)
- Dependency-risk baseline comparison and secret-drift detection across commits
- Connectors for Syft, Grype, Trivy, Dependabot, Renovate, GitGuardian, Semgrep
- Provenance and signing workflow support (Sigstore / Cosign)
- Hosted AI provider implementations behind the existing abstraction

## Security notes

Tracepack is a review tool and does not transmit data to external services by default. Do not paste real secrets into shared demos. If Tracepack surfaces a real credential, treat it as compromised and rotate it immediately. All example files use clearly synthetic, non-functional values.

## Contributing

Issues and pull requests are welcome. Please keep changes focused on secrets, SBOM, and dependency inventory review (Kubernetes, Dockerfile, CI/CD, and IaC analysis belong to sibling modules). Add or update tests for any behavior change, run `pytest` and the frontend checks before opening a PR, and never commit real secrets or generated artifacts (`node_modules`, `.venv`, lockless build output).
