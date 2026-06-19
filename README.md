# Tracepack

Tracepack is a secret and dependency inventory review tool for DevOps, DevSecOps, AppSec, and platform teams. It catches secret-like values, dependency drift, risky package scripts, remote install patterns, and lightweight SBOM gaps before they reach CI or production.

![Tracepack dashboard preview](docs/images/tracepack-dashboard.svg)

## What Tracepack does

Tracepack reviews common developer inputs and produces a stable JSON result that can be used by a dashboard, CI gate, or a future OpsDeck integration.

Supported inputs in this starter:

- `package.json`
- `requirements.txt`
- `.env`-style files
- mixed dependency and environment snippets

The analyzer currently detects:

- private key markers
- AWS access key ID patterns
- secret-like environment variables
- floating npm dependency versions
- unpinned Python requirements
- remote install sources
- remote script execution in package scripts
- missing package license metadata
- empty SBOM inventory signals

## Why it exists

Most teams discover leaked tokens or dependency drift after a pull request has already landed. Tracepack is designed to sit earlier in the workflow: during local review, CI, or a future OpsDeck run. It is not a full vulnerability scanner yet. It is a practical foundation for secret hygiene, lightweight SBOM generation, and supply chain review.

## Architecture

![Tracepack workflow](docs/images/tracepack-flow.svg)

```text
apps/api   FastAPI analyzer API
apps/web   Next.js review UI
docs       Local README images
examples   Safe demo inputs
```

## Quick start with Docker Compose

```bash
docker compose up --build
```

Then open:

```text
http://localhost:3000
```

API runs on:

```text
http://localhost:8000
```

## Manual backend setup

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

On Windows PowerShell:

```powershell
cd apps\api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Manual frontend setup

```bash
cd apps/web
npm install
npm run dev
```

## Environment variables

```text
CORS_ORIGINS=http://localhost:3000
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
AI_PROVIDER=none
```

AI is disabled by default. The project is designed so an AI remediation provider can be added later without breaking deterministic analysis.

## API endpoints

```text
GET  /health
GET  /ready
GET  /api/rules
GET  /api/examples
POST /api/analyze
```

Example request:

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"content":"API_TOKEN=demo_token_replace_me","input_type":"env"}'
```

## Result model

The analyzer returns:

- score and grade
- detected input type
- package inventory
- secret signal count
- severity counts
- category counts
- findings with remediation
- recommended next steps
- stable JSON shape for future OpsDeck ingestion

## Scoring model

Tracepack starts at 100 and subtracts points based on severity and confidence:

```text
critical  30 points × confidence
high      18 points × confidence
medium     9 points × confidence
low        3 points × confidence
info       0 points
```

Grades:

```text
A  90+
B  75-89
C  60-74
D  40-59
F  below 40
```

## Testing

Backend tests:

```bash
cd apps/api
pip install -r requirements.txt
pytest
```

Frontend checks:

```bash
cd apps/web
npm install
npm run typecheck
npm run build
```

## GitHub readiness

The repository intentionally excludes:

- `node_modules`
- `.venv`
- local databases
- real secrets
- build output
- temporary files

## Integration plan with OpsDeck

Tracepack is meant to become a standalone module first and an OpsDeck connector later. The integration contract should stay simple:

- POST analysis input to Tracepack
- receive stable JSON result
- store result as an OpsDeck run
- normalize findings into OpsDeck finding schema
- attach SBOM output to project evidence

## Roadmap

Near-term:

- Add lockfile parsing
- Add `pyproject.toml` support
- Add CycloneDX-style JSON export
- Add SARIF export
- Add Playwright E2E tests
- Add optional AI remediation provider abstraction

Later:

- GitHub PR comments
- GitLab merge request comments
- SBOM diff across commits
- baseline policy comparison
- dependency risk scoring
- signed SBOM and provenance workflow support
- integration with Syft, Grype, Trivy, OSV, and dependency review APIs

## Security notes

Tracepack is a review tool. It does not upload data to external services by default. If an AI provider is added later, it should be opt-in, clearly documented, and safe for sensitive inputs.

Do not submit real secrets to public demos. If Tracepack finds a real credential, rotate it immediately and treat it as compromised.
