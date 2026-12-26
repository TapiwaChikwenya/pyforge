# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

CDN pin: Pyodide **v314.0.3**. Stable upstream is 314.0.8; do not bump without `tests/pyodide/run_compat.py`.

## Features

- Learning path dashboard with stage collapse, stack-tier chips, and project cards
- First-hour onboarding CTA and resume CTA (`exercise_titles` on `/api/curriculum`)
- Deep links `?project=&exercise=`
- Local `/api/run`, `/api/lint`, and `/api/scratch` (scratch is API-only)
- Hosted Pyodide execution; `runtime: local` JVM exercises expose a copyable launch command
- Browser lint re-runs after pyflakes finishes installing
- Mentor debrief after repeated fails
- Spaced review desk
- Portfolio markdown and honor-system certificate
- Friction analytics (`GET /api/analytics/friction`) — hosted ranking is deployment-wide
- Community solutions after a pass
- GitHub OAuth on hosted, merge-on-login, anonymous `localStorage` progress
- FastAPI validation errors are shown as field messages, not a generic failure

## HTTP routes

| Route | Methods | Mode | Purpose |
|---|---|---|---|
| `/` | GET | both | SPA |
| `/static/*` | GET | both | CSS/JS |
| `/healthz` | GET | both | Liveness |
| `/api/docs` | GET | both | OpenAPI |
| `/api/curriculum` | GET | both | Projects, stages, progress, titles |
| `/api/project/{pid}` | GET | both | One project |
| `/api/me` | GET | hosted | Signed-in user |
| `/api/progress` | GET | both | Progress JSON |
| `/api/progress/exercise` | POST | both | Record or clear a pass |
| `/api/milestone` | POST | both | Toggle a milestone |
| `/api/progress/merge` | POST | hosted | Merge anonymous progress |
| `/api/onboarding` | GET | both | First-hour payload |
| `/api/portfolio` | GET, POST | both | Portfolio stats |
| `/api/portfolio.md` | GET, POST | both | Download README |
| `/api/certificate` | GET, POST | both | Honor-system certificate |
| `/api/analytics/event` | POST | both | Learning events |
| `/api/analytics/friction` | GET | both | Drop-off ranking |
| `/api/review` | POST | both | Review queue |
| `/api/solutions/{exercise_id}` | GET, POST | both | Community solutions |
| `/api/run` | POST | local | Sandboxed exercise run |
| `/api/scratch` | POST | local | Sandboxed free-run |
| `/api/lint` | POST | local | pyflakes/syntax lint |
| `/auth/login` `/auth/callback` `/auth/logout` | GET/POST | hosted | GitHub OAuth |

## Quick start (local)

```bash
docker compose up -d --build
# open http://localhost:8000
```

Optional profiles (see the Environment tab in each project):

```bash
docker compose --profile db up -d
docker compose --profile db --profile spark up -d
docker compose --profile db --profile spark --profile airflow up -d
```

## Docs

| Doc | When to read it |
|-----|-----------------|
| [RUNBOOK.md](RUNBOOK.md) | Day-to-day local stack, credentials, learning path, troubleshooting |
| [DEPLOY.md](DEPLOY.md) | Hosted deploy (Compose + Caddy), security model, checklists |
| [AWS.md](AWS.md) | AWS / ALB notes |
| [TESTING.md](TESTING.md) | Manual + automated test rehearsal |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Security, migrations, rate limits, backups |
| [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md) | Onboarding, mentor, review, portfolio, analytics |
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy after Route 53 domain |

## Develop / test

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # only if you need the local exercise runner

pytest tests/test_app.py tests/test_learning_features.py tests/test_frontend_assets.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs `tests/test_app.py`, `tests/test_frontend_assets.py`, the exercise
harness (`--skip-heavy`), a hosted smoke check (`/api/run` must 404), and
Terraform validate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
