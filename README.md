# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

The UI is `app/static/index.html` plus `app.js`, `features.js`, and `app.css`.

## Features

| Feature | Surfaces |
|---|---|
| Curriculum path | Dashboard stages, project cards, exercise checks |
| First-hour onboarding | Task Forge / `tf-1` |
| Mentor debrief | Unlocks after 3 failed checks |
| Spaced review | Review desk |
| Portfolio + certificate | Honor-system export |
| Friction analytics | Event stream + drop-off ranking for this deployment |
| Community solutions | Alternate solutions after a pass |
| Local deep links | Hosted `runtime: local` exercises copy a launch script |
| Resume | Dashboard CTA records `resume_open` and reopens the last exercise |
| Scratch pad | `POST /api/scratch` in local mode (API; no dedicated UI) |
| Optional stacks | Compose profiles `db`, `spark`, `airflow` |

`exercise_open` is recorded when a learner expands an exercise, not once per exercise when a project page loads.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/healthz` | Liveness |
| GET | `/api/curriculum` | Projects, stages, progress, mode |
| GET | `/api/project/{pid}` | One project |
| GET | `/api/me` | Hosted current user |
| POST | `/api/progress/exercise` | Record or clear a pass |
| POST | `/api/milestone` | Toggle a milestone |
| POST | `/api/progress/merge` | Fold anonymous progress into an account |
| POST | `/api/run` | Local sandboxed execution only |
| POST | `/api/lint` | Local pyflakes only |
| POST | `/api/scratch` | Local scratch evaluation |
| GET/POST | `/api/portfolio`, `/api/certificate` | Completion artifacts |
| POST | `/api/review` | Review queue |
| POST | `/api/analytics/event` | Learning events, including `resume_open` |
| GET | `/api/analytics/friction` | Drop-off ranking |
| GET | `/api/solutions/{exercise_id}` | Community solutions after a pass |
| GET | `/auth/login`, `/auth/callback`, `/auth/logout` | Hosted GitHub OAuth |

A bad `?project=` deep link returns to the dashboard instead of leaving the first paint broken.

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
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy after a Route 53 domain |

## Develop / test

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # local exercise runner

pytest tests/test_app.py tests/test_learning_features.py tests/test_runner_sandbox.py tests/test_frontend_assets.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs those unit/API modules, the frontend selector contract, the exercise harness (skipping heavy Spark), a hosted smoke check (`/api/run` must 404), and Terraform validate.

## Pins

- Pyodide CDN: `v314.0.3` (compat harness pin). Stable upstream is newer; do not bump without `tests/pyodide/run_compat.py`.
- Hosted milestones and exercise passes are browser-verified.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
