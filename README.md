# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

## Features

- Learning path dashboard with stages, stack-tier chips, and a resume CTA
- Project workspace: brief, milestones, exercises, under-the-hood notes, interview drills, environment
- First-hour onboarding, mentor debriefs after repeated fails, spaced review desk
- Portfolio markdown export and an honor-system certificate
- Community solutions after a pass
- Friction analytics (`exercise_open`, run/fail/pass, onboarding, review, portfolio, mentor, solutions)
- Local `/api/run`, `/api/lint`, `/api/scratch`; hosted Pyodide run + in-browser lint
- GitHub OAuth in hosted mode; local mode is single-user
- Curriculum markdown is sanitized before render; resource links allow only `http`/`https`

## HTTP routes

| Method | Path | Mode | Notes |
|---|---|---|---|
| GET | `/`, `/static/*` | both | SPA and assets |
| GET | `/healthz` | both | Hosted returns 503 when Postgres is down |
| GET | `/api/docs` | both | OpenAPI UI |
| GET | `/api/curriculum` | both | Short cache for anonymous hosted |
| GET | `/api/project/{pid}` | both | |
| GET | `/api/me` | hosted | Current GitHub user |
| GET | `/api/progress` | both | Empty server blob for anonymous hosted |
| GET | `/api/onboarding` | both | First-hour payload |
| POST | `/api/progress/exercise` | both | Hosted: honor-system pass; local: clear only |
| POST | `/api/milestone` | both | Hosted requires sign-in |
| POST | `/api/progress/merge` | hosted | |
| GET/POST | `/api/portfolio`, `/api/portfolio.md`, `/api/certificate` | both | Anonymous hosted POST sends sanitized progress |
| POST | `/api/analytics/event` | both | Allowlisted events; unauthenticated by design |
| GET | `/api/analytics/friction` | both | Deployment-wide drop-off ranking |
| POST | `/api/review` | both | Client supplies review timestamps |
| GET/POST | `/api/solutions/{exercise_id}` | both | Gated on a recorded pass |
| POST | `/api/run`, `/api/lint`, `/api/scratch` | local only | Hosted smoke asserts `/api/run` is 404 |
| GET | `/auth/login`, `/auth/callback` | hosted | GitHub OAuth with signed `state` |
| GET/POST | `/auth/logout` | hosted | |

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
| [infra/terraform/README.md](infra/terraform/README.md) | **AWS deploy** after Route 53 domain (near one-click) |

## Develop / test

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # only if you need the local exercise runner

pytest tests/test_app.py tests/test_frontend_assets.py tests/test_learning_features.py -q
python tests/test_exercises.py --skip-heavy
```

CI (GitHub Actions) runs `tests/test_app.py`, `tests/test_frontend_assets.py`,
the exercise harness (skipping heavy Spark), a hosted smoke check (`/api/run`
must 404), and Terraform validate. `tests/test_learning_features.py` is part of
the local suite.

Hosted Pyodide stays on the pinned `v314.0.3` CDN build until
`tests/pyodide/run_compat.py` is re-run against a newer release. Stable upstream
is 314.0.8.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
