# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

## Features

| Feature | What ships |
|---|---|
| Curriculum path | 34 projects across 10 stages, with brief, milestones, exercises, under-the-hood notes, interview Q&A, environment |
| Local runner | `POST /api/run` sandboxed subprocess |
| Hosted runner | Pyodide in the browser. Pin: `PYODIDE_INDEX_URL` default `https://cdn.jsdelivr.net/pyodide/v314.0.3/full/` |
| Lint | Local `POST /api/lint`; hosted lints in the browser after pyflakes loads |
| Scratch | Local-only `POST /api/scratch` |
| Progress | Local JSON; hosted Postgres when signed in; anonymous hosted progress in `localStorage` |
| Honor system | Hosted passes are browser-verified. Do not treat checkmarks as certificates without proctoring |
| Onboarding | First-hour card (`GET /api/onboarding`) |
| Resume | Dashboard resume CTA from last project/exercise |
| Mentor | Unlocks after repeated failed checks |
| Review desk | Spaced review of weak exercises and interview drills (`POST /api/review`) |
| Portfolio | Markdown portfolio and honor-system certificate |
| Community solutions | Alternate solutions after a pass |
| Analytics | Event stream and friction ranking. A non-list `analytics.json` is reset instead of crashing the report |
| Deep links | `?project=` opens a project; `runtime: local` exercises expose a launch script |
| Auth (hosted) | GitHub OAuth at `/auth/login`, `/auth/callback`, `/auth/logout` |

## HTTP routes

| Method | Path | Mode |
|---|---|---|
| GET | `/` | UI |
| GET | `/static/*` | both |
| GET | `/healthz` | both |
| GET | `/api/docs` | both |
| GET | `/api/curriculum` | both |
| GET | `/api/project/{pid}` | both |
| GET | `/api/me` | hosted |
| GET | `/api/progress` | both |
| POST | `/api/progress/exercise` | both |
| POST | `/api/progress/merge` | hosted |
| POST | `/api/milestone` | both |
| GET | `/api/onboarding` | both |
| GET/POST | `/api/portfolio`, `/api/portfolio.md`, `/api/certificate` | both |
| POST | `/api/review` | both |
| GET/POST | `/api/solutions/{exercise_id}` | both |
| POST | `/api/analytics/event` | both |
| GET | `/api/analytics/friction` | both |
| POST | `/api/run`, `/api/lint`, `/api/scratch` | local only |
| GET | `/auth/login`, `/auth/callback`, `/auth/logout` | hosted |

SPA desks: dashboard, project workspace, portfolio, review, friction. Shareable query: `/?project={pid}&exercise={eid}`.

## Environment

| Variable | Purpose |
|---|---|
| `PYFORGE_MODE` | `local` (default) or `hosted` |
| `BASE_URL` | Public origin for OAuth redirects |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | Hosted GitHub sign-in |
| `SECRET_KEY` | Session signing |
| `DATABASE_URL` | Hosted Postgres |
| `ALLOW_ANONYMOUS` | Hosted anonymous browsing (default true) |
| `COOKIE_SECURE` | Secure session cookie |
| `RATE_LIMIT_WRITES_PER_MINUTE` | Write throttle |
| `RATE_LIMIT_DB` | Optional rate-limit SQLite path |
| `TRUST_PROXY` | Trust proxy client IP headers |
| `PYODIDE_INDEX_URL` | Hosted Pyodide CDN (pinned) |
| `CURRICULUM_CACHE_SECONDS` | Anonymous curriculum cache |

See `.env.hosted.example` and `app/config.py`. Compose-hosted also sets `POSTGRES_PASSWORD` and `SITE_ADDRESS`.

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

## Docs

| Doc | When to read it |
|-----|-----------------|
| [RUNBOOK.md](RUNBOOK.md) | Day-to-day local stack |
| [DEPLOY.md](DEPLOY.md) | Hosted deploy and security model |
| [AWS.md](AWS.md) | AWS / ALB notes |
| [TESTING.md](TESTING.md) | Manual and automated rehearsal |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Security, migrations, rate limits, backups |
| [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md) | Onboarding, mentor, review, portfolio, analytics |
| [docs/UI_EXPLORATION.md](docs/UI_EXPLORATION.md) | UI notes |
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy |
| [tests/pyodide/README.md](tests/pyodide/README.md) | Pyodide compatibility harness |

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

CI runs unit tests, the exercise harness (`--skip-heavy`), a hosted smoke check (`/api/run` must 404), and Terraform validate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The server validates known exercise IDs and requires sign-in for cross-device storage; it does **not** re-execute checks. Local mode records a pass only when `/api/run` checks succeed.

## License

MIT — see [LICENSE](LICENSE).
