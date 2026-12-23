# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

Pyodide on main is pinned at **v314.0.3**. Stable upstream is **314.0.8**. Do
not bump the CDN without `tests/pyodide/run_compat.py`.

## Learning features

These ship in the SPA and are documented in [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md):

| Feature | What the learner sees |
|---|---|
| First-hour onboarding | Dashboard card into Task Forge / `tf-1` |
| Resume | Continue the last project; curriculum includes exercise titles |
| Progressive stack unlock | `stack_tier` chips and Environment-tab compose commands |
| Mentor mode | Debrief after 3 failed checks; no full solution dump |
| Spaced review | Review desk of weak exercises and interview drills |
| Portfolio / certificate | Markdown export and honor-system certificate |
| Community solutions | Alternate solutions after a recorded pass |
| Friction analytics | Event stream and drop-off ranking |
| Local deep links | Hosted `runtime: local` exercises expose a compose launch script |
| Scratch / lint / run | Local `/api/run` and `/api/lint`; hosted Pyodide in the browser |

## Quick start (local)

```bash
docker compose up -d --build
# open http://localhost:8000
```

Optional profiles (Environment tab in each project):

```bash
docker compose --profile db up -d
docker compose --profile db --profile spark up -d
docker compose --profile db --profile spark --profile airflow up -d
```

## API (main)

```
GET  /api/curriculum
GET  /api/project/{pid}
GET  /api/me
POST /api/progress/exercise
POST /api/milestone
POST /api/progress/merge
POST /api/run                 local only
POST /api/lint                local only
GET  /api/onboarding
GET  /api/portfolio
GET  /api/certificate
POST /api/review
GET  /api/solutions/{id}
POST /api/analytics/event
GET  /api/analytics/friction
GET  /auth/github             hosted
```

Analytics `meta` is capped at 2,000 JSON characters. The app CSP allows
Pyodide to reach `cdn.jsdelivr.net`, `pypi.org`, and `files.pythonhosted.org`
so package installs still work when traffic does not pass through Caddy.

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
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy after Route 53 |

## Develop / test

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # local exercise runner

pytest tests/test_app.py tests/test_learning_features.py tests/test_frontend_assets.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs unit tests, the exercise harness (skipping heavy Spark), a hosted
smoke check (`/api/run` must 404), and Terraform validate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
