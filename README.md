# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises · 178 self-checked milestones. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

Two hosted exercises (`fs-3`, `ss-3`) stay `runtime: local` and show a Docker deep-link instead of Pyodide.

## Features

- Learning path dashboard with stages, stack-tier chips (`light` / `db` / `spark` / `full`), and a resume CTA
- Project workspace: brief, milestones, exercises, under-the-hood notes, interview drills, environment
- First-hour onboarding, mentor debriefs after repeated fails, spaced review desk
- Portfolio markdown export and an honor-system certificate
- Community solutions after a pass
- Friction analytics for allowlisted events (`exercise_open`, run/fail/pass, onboarding, review, portfolio, mentor, solutions)
- Local `/api/run`, `/api/lint`, `/api/scratch`; hosted Pyodide run + in-browser lint
- GitHub OAuth in hosted mode; local mode is single-user
- Deep links `/?project=&exercise=`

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
| POST | `/api/analytics/event` | both | Allowlisted events |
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

## Configuration

| Variable | Purpose |
|---|---|
| `PYFORGE_MODE` | `local` (default) or `hosted` |
| `BASE_URL` | OAuth callback and cookie origin |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | Hosted sign-in |
| `SECRET_KEY` | Session and OAuth state signing |
| `DATABASE_URL` | Postgres progress in hosted mode |
| `COOKIE_SECURE` | Cookie `Secure` flag |
| `ALLOW_ANONYMOUS` | When `false`, hosted UI/API require sign-in |
| `TRUST_PROXY` | Trust the rightmost `X-Forwarded-For` hop |
| `RATE_LIMIT_WRITES_PER_MINUTE` / `RATE_LIMIT_DB` | Shared write rate limit |
| `PYODIDE_INDEX_URL` | CDN pin, currently `v314.0.3` |
| `CURRICULUM_CACHE_SECONDS` | Anonymous curriculum cache |
| `POSTGRES_PASSWORD`, `SITE_ADDRESS` | Hosted Compose + Caddy |

See `.env.hosted.example`.

## Docs

| Doc | When to read it |
|-----|-----------------|
| [RUNBOOK.md](RUNBOOK.md) | Day-to-day local stack, credentials, learning path, troubleshooting |
| [DEPLOY.md](DEPLOY.md) | Hosted deploy (Compose + Caddy), security model, checklists |
| [AWS.md](AWS.md) | AWS / ALB notes |
| [TESTING.md](TESTING.md) | Manual + automated test rehearsal |
| [docs/ENGINEERING.md](docs/ENGINEERING.md) | Security, migrations, rate limits, backups |
| [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md) | Onboarding, mentor, review, portfolio, analytics |
| [docs/UI_EXPLORATION.md](docs/UI_EXPLORATION.md) | UI notes |
| [infra/terraform/README.md](infra/terraform/README.md) | **AWS deploy** after Route 53 domain (near one-click) |

## Develop / test

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # only if you need the local exercise runner

pytest tests/test_app.py tests/test_frontend_assets.py tests/test_learning_features.py tests/test_runner_sandbox.py tests/test_pyodide_pin.py -q
python tests/test_exercises.py --skip-heavy
```

CI (GitHub Actions) runs `tests/test_app.py`, `tests/test_frontend_assets.py`,
the exercise harness (skipping heavy Spark), a hosted smoke check (`/api/run`
must 404), and Terraform validate. Learning-feature, sandbox, and Pyodide-pin
tests are part of the local suite.

Hosted Pyodide stays on the pinned `v314.0.3` CDN build until
`tests/pyodide/run_compat.py` is re-run against a newer release. Stable
upstream is 314.0.8. 315.0.0a3 is a pre-release and is not a candidate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
