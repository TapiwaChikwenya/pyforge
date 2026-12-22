# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

Hosted Pyodide is pinned to CDN `v314.0.3`. Upstream stable is `314.0.8`
(13 Nov 2026). Do not bump the CDN without `tests/pyodide/run_compat.py`.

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

## Features

| Feature | Where it shows up |
|---|---|
| Learning path dashboard | `/` after boot |
| Project workspace, exercises, milestones, interview prompts | `GET /api/project/{pid}` |
| Local sandboxed runner and pyflakes lint | `POST /api/run`, `POST /api/lint` (local only) |
| Hosted browser execution | Pyodide in the visitor's browser |
| GitHub sign-in | `/auth/login`, `/auth/callback` when OAuth is configured |
| First-hour onboarding | Dashboard hero CTA → Task Forge |
| Progressive stack unlock | `stack_tier` chips and Environment tab |
| Mentor debrief after repeated fails | Exercise panel |
| Spaced review desk | Review UI + `POST /api/review` |
| Portfolio markdown and honor-system certificate | `/api/portfolio`, `/api/portfolio.md`, `/api/certificate` |
| Friction analytics | `POST /api/analytics/event`; `GET /api/analytics/friction` is local-open and hosted sign-in |
| Community solutions after a pass | `/api/solutions/{exercise_id}` |
| Local deep links for JVM exercises | `?project=&exercise=` plus copyable launch commands |
| Rate limits on writes | SQLite limiter |

## API

```
GET  /api/curriculum            projects + stages + progress + mode/user
GET  /api/project/{pid}         one project with exercises and interview Q&A
GET  /api/me                    current user (hosted)
GET  /api/progress              current progress snapshot
POST /api/progress/exercise     hosted: record a browser-verified pass (honor system)
                                local: clear a pass only; a pass comes from /api/run
POST /api/milestone             toggle a milestone
POST /api/progress/merge        fold anonymous progress into an account
POST /api/run                   LOCAL MODE ONLY — sandboxed execution
POST /api/lint                  LOCAL MODE ONLY — pyflakes (browser lints itself)
GET  /api/onboarding            first-hour project pointer
POST /api/review                spaced review queue
GET  /api/portfolio             portfolio stats
GET  /api/portfolio.md          portfolio markdown
GET  /api/certificate           honor-system certificate HTML
POST /api/analytics/event       learning event
GET  /api/analytics/friction    drop-off ranking (hosted: signed-in only)
GET/POST /api/solutions/{id}    community solutions after a pass
GET  /healthz                   liveness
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

pytest tests/test_app.py tests/test_learning_features.py tests/test_frontend_assets.py tests/test_runner_sandbox.py tests/test_pyodide_pin.py -q
python tests/test_exercises.py --skip-heavy
```

CI (GitHub Actions) currently runs `tests/test_app.py`, frontend selector
checks, the exercise harness (skipping heavy Spark), a hosted smoke check
(`/api/run` must 404), and Terraform validate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

Anonymous hosted milestone counts ignore indexes outside `0 .. milestones_total-1`.

## License

MIT — see [LICENSE](LICENSE).
