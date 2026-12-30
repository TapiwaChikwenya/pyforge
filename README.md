# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

**34 projects · 10 stages · 85 exercises.** Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

## Features

- Curriculum dashboard with stages, stack-tier chips, and first-hour onboarding
- Exercise workspace: editor, lint, run, checks, interview prompts
- Local `/api/run` sandbox; hosted Pyodide (`PYODIDE_INDEX_URL`, pinned `v314.0.3`)
- Progress, milestones, merge of anonymous browser progress after sign-in
- Resume card for the last project and exercise
- Mentor panel after repeated failures
- Spaced review desk and interview drills
- Portfolio markdown export and honor-system certificate
- Friction analytics (`POST /api/analytics/event`, `GET /api/analytics/friction`)
- Community solutions gated on a recorded pass
- Deep links: `/?project=<id>&exercise=<id>`
- GitHub OAuth on hosted deployments
- Rate-limited writes, `/healthz`, optional Compose profiles for db / Spark / Airflow

Hosted OpenAPI (`/api/docs`, `/redoc`, `/openapi.json`) is disabled. Local mode
keeps `/api/docs`.

## Quick start (local)

```bash
docker compose up -d --build
# open http://localhost:8000
```

Optional profiles:

```bash
docker compose --profile db up -d
docker compose --profile db --profile spark up -d
docker compose --profile db --profile spark --profile airflow up -d
```

## HTTP routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | SPA |
| GET | `/healthz` | Liveness, mode, project count |
| GET | `/api/curriculum` | Projects, stages, progress |
| GET | `/api/project/{pid}` | One project; unknown ids return 404 |
| GET | `/api/me` | Hosted session user |
| GET | `/api/progress` | Current progress |
| POST | `/api/progress/exercise` | Record or clear a pass |
| POST | `/api/progress/merge` | Fold anonymous progress into an account |
| POST | `/api/milestone` | Toggle a milestone |
| GET | `/api/onboarding` | First-hour target |
| GET/POST | `/api/portfolio` `/api/portfolio.md` `/api/certificate` | Completion artifacts |
| POST | `/api/analytics/event` | Learning events; `meta` is size-capped |
| GET | `/api/analytics/friction` | Drop-off ranking |
| POST | `/api/review` | Review queue |
| GET/POST | `/api/solutions/{exercise_id}` | Community solutions after a pass |
| POST | `/api/run` `/api/scratch` `/api/lint` | Local mode only |
| | `/auth/*` | Hosted GitHub OAuth |

Unknown `?project=` links fall back to the dashboard instead of leaving a blank page.

## Environment

Local Compose needs no hosted secrets. Hosted deploys copy `.env.hosted.example`:

| Variable | Purpose |
|---|---|
| `PYFORGE_MODE` | `local` or `hosted` |
| `BASE_URL` | Public origin and OAuth callback base |
| `SECRET_KEY` | Session signing |
| `DATABASE_URL` | Hosted Postgres |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | OAuth |
| `COOKIE_SECURE` | HTTPS-only cookies |
| `ALLOW_ANONYMOUS` | Browse without sign-in |
| `TRUST_PROXY` | Honor `X-Forwarded-For` behind Caddy |
| `PYODIDE_INDEX_URL` | Browser runtime CDN |
| `RATE_LIMIT_WRITES_PER_MINUTE` | Per-IP write budget |

## Docs

| Doc | When to read it |
|-----|-----------------|
| [RUNBOOK.md](RUNBOOK.md) | Local stack, credentials, learning path |
| [DEPLOY.md](DEPLOY.md) | Hosted Compose + Caddy |
| [AWS.md](AWS.md) | AWS / ALB notes |
| [TESTING.md](TESTING.md) | Manual and automated rehearsal |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Security, migrations, rate limits, backups |
| [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md) | Onboarding, mentor, review, portfolio, analytics |
| [docs/UI_EXPLORATION.md](docs/UI_EXPLORATION.md) | UI notes |
| [infra/terraform/README.md](infra/terraform/README.md) | AWS Terraform |
| [tests/PYODIDE_COMPAT.md](tests/PYODIDE_COMPAT.md) | Browser exercise coverage |

## Develop / test

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # local exercise runner

pytest tests/test_app.py tests/test_frontend_assets.py tests/test_learning_features.py tests/test_runner_sandbox.py tests/test_pyodide_pin.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs unit tests, frontend selector checks, learning-feature APIs, the
exercise harness (`--skip-heavy`), a hosted smoke check (`/api/run` must 404),
and Terraform validate.

## Hosted progress trust

Hosted exercise passes are **browser-verified** (honor system). The server
validates known exercise IDs and requires sign-in for cross-device storage; it
does **not** re-execute checks. Local mode records a pass only when `/api/run`
checks succeed. Details: [DEPLOY.md](DEPLOY.md).

Pyodide on `main` stays on CDN `v314.0.3`. Stable upstream is newer; bump the
pin deliberately.

## License

MIT — see [LICENSE](LICENSE).
