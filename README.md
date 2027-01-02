# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

Hosted exercise passes are an **honor system**. The server checks exercise IDs and requires sign-in for cross-device storage. It does not re-execute checks.

CDN pin on main: Pyodide **v314.0.3**. Latest stable upstream is **314.0.8** (2026-11-13). `315.0.0a3` is a pre-release. Do not bump the CDN unattended.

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

Deep links: `/?project=<project_id>&exercise=<exercise_id>`.

## Features that ship

- Curriculum of 34 projects / 85 exercises, including local-only Spark exercises
- Local `/api/run`, `/api/scratch`, `/api/lint` (hosted returns 404 for these)
- Hosted Pyodide execution and in-browser lint
- First-hour onboarding, resume CTA, progressive stack tiers
- Mentor debrief after repeated fails
- Spaced review desk and interview drills
- Portfolio markdown export and honor-system certificate
- Community solutions after a pass
- Friction analytics (`GET /api/analytics/friction`) — aggregates events stored on **this server**, not only the current browser
- GitHub OAuth on hosted deployments
- Anonymous hosted progress in `localStorage`, merged on sign-in
- Rate-limited POST writes, security headers, `/healthz`
- Docker local profiles for warehouse / Spark / Airflow
- Hosted Compose + Caddy, AWS Terraform path, Postgres backups

## Routes

| Method | Path | Notes |
|---|---|---|
| GET | `/` | SPA |
| GET | `/static/*` | Frontend assets |
| GET | `/healthz` | Liveness; hosted returns 503 if Postgres is down |
| GET | `/api/docs` | OpenAPI UI |
| GET | `/api/curriculum` | Projects, mode, optional user/progress |
| GET | `/api/project/{pid}` | One project; 404 if unknown |
| GET | `/api/me` | Current user / auth flags |
| GET | `/api/progress` | Signed-in or local progress |
| GET | `/api/onboarding` | First-hour payload |
| GET/POST | `/api/portfolio` `/api/portfolio.md` | Portfolio artifact |
| GET/POST | `/api/certificate` | Honor-system certificate |
| GET/POST | `/api/solutions/{exercise_id}` | Gated community solutions |
| POST | `/api/progress/exercise` | Record a pass |
| POST | `/api/milestone` | Toggle a milestone |
| POST | `/api/progress/merge` | Hosted: merge anonymous progress after sign-in |
| POST | `/api/analytics/event` | Whitelisted learning events |
| GET | `/api/analytics/friction` | Drop-off ranking |
| POST | `/api/review` | Persist review state |
| POST | `/api/run` `/api/scratch` `/api/lint` | **Local only** |
| GET | `/auth/login` `/auth/callback` | GitHub OAuth |
| GET/POST | `/auth/logout` | Clear session |

Header progress counts only known exercise IDs and valid milestone indexes, and never displays above 100%.

## Environment

| Variable | Default | Purpose |
|---|---|---|
| `PYFORGE_MODE` | `local` | `local` or `hosted` |
| `BASE_URL` | `http://localhost:8000` | Hosted OAuth redirects |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | empty | Enables GitHub sign-in |
| `SECRET_KEY` | random per boot | Session signing |
| `DATABASE_URL` | empty | Hosted Postgres DSN |
| `COOKIE_SECURE` | true when `BASE_URL` is https | Session cookie flag |
| `ALLOW_ANONYMOUS` | `true` | Hosted anonymous browsing |
| `RATE_LIMIT_WRITES_PER_MINUTE` | `120` | POST write limit |
| `RATE_LIMIT_DB` | empty | Optional SQLite path for the limiter |
| `TRUST_PROXY` | true when hosted | Honor proxy client IP headers |
| `PYODIDE_INDEX_URL` | jsDelivr v314.0.3 | Browser Python runtime |
| `CURRICULUM_CACHE_SECONDS` | `60` | Anonymous curriculum cache |

Hosted Compose also uses `SITE_ADDRESS` and `POSTGRES_PASSWORD` (see `.env.hosted.example`). Backup script knobs are listed in `scripts/backup_postgres.sh`.

## Docs

| Doc | When to read it |
|-----|-----------------|
| [RUNBOOK.md](RUNBOOK.md) | Local stack, credentials, learning path |
| [DEPLOY.md](DEPLOY.md) | Hosted Compose + Caddy |
| [AWS.md](AWS.md) | AWS / ALB notes |
| [TESTING.md](TESTING.md) | Manual + automated rehearsal |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Security, migrations, rate limits |
| [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md) | Onboarding, mentor, review, portfolio, analytics |
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy |

## Develop / test

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # local exercise runner only

pytest tests/test_app.py tests/test_frontend_assets.py tests/test_learning_features.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs unit tests, the exercise harness (skipping heavy Spark), a hosted smoke check (`/api/run` must 404), and Terraform validate.

Do not apply Dependabot PRs unattended. Do not commit `.ci-venv`.

## Market context (2027-01-02)

Beginner Python products cluster around Codecademy (guided syntax paths), DataCamp (data-focused browser exercises), and Exercism (free mentor practice). PyForge's gap is a self-hostable path that continues from Python into SQL, ETL, Spark, and Airflow, with a hosted Pyodide mode that never runs visitor code on the server.

## Hosted progress trust

Hosted passes are browser-verified. Do not treat checkmarks as certificates or leaderboard proof without a separate proctoring layer. Local mode records a pass only when `/api/run` checks succeed.

## License

MIT — see [LICENSE](LICENSE).
