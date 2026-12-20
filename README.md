# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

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

### Curriculum workspace
- **Purpose:** teach Python through data engineering and AI with project exercises and interview prompts.
- **Scope:** dashboard path, project page, CodeMirror editor, lint, run, milestones.
- **Inputs / outputs:** learner code in; pass/fail, stdout, and progress out.
- **Failure paths:** local `/api/run` is absent in hosted mode (404). Hosted checks run in the browser.

### Dual runtime
- **Local:** sandboxed subprocess, `POST /api/run`, `POST /api/lint`, `POST /api/scratch`.
- **Hosted:** Pyodide from `PYODIDE_INDEX_URL` (pinned to **v314.0.3**). Stable upstream is 314.0.8; this branch does not bump the CDN without `tests/pyodide/run_compat.py`.

### Progress and accounts
- **Local:** `app/data/progress.json`.
- **Hosted signed-in:** GitHub OAuth, Postgres rows, `POST /api/progress/exercise`, `POST /api/milestone`, `POST /api/progress/merge`.
- **Hosted anonymous:** browser `localStorage`. A partial blob is repaired to `{exercises, milestones}` before a write.
- A hosted pass that succeeds in the browser stays a pass if the later account save fails; the UI says the save failed.

### Learning loop
Documented in [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md):

| Feature | Surface |
|---|---|
| First-hour onboarding | `GET /api/onboarding` → Task Forge / `tf-1` |
| Stack tiers | `light` / `db` / `spark` / `full` chips and Environment tab |
| Mentor | unlocks after 3 failed checks |
| Review desk | `POST /api/review` |
| Portfolio + certificate | `/api/portfolio`, `/api/certificate` (honor system when hosted) |
| Community solutions | `GET /api/solutions/{exercise_id}` after a pass |
| Friction analytics | `POST /api/analytics/event`, `GET /api/analytics/friction` |
| Deep links | `?project=&exercise=` |

Analytics writes take a cross-process file lock so the two hosted uvicorn workers do not drop events.

### Health and deploy
- `GET /healthz` — local always ready; hosted returns 503 when Postgres is down, or when `DATABASE_URL` is set and the store is missing.
- Hosted Compose + Caddy: [DEPLOY.md](DEPLOY.md). AWS notes: [AWS.md](AWS.md). Terraform: [infra/terraform/README.md](infra/terraform/README.md).

## API

| Method | Path | Mode |
|---|---|---|
| GET | `/api/curriculum` | both |
| GET | `/api/project/{pid}` | both |
| GET | `/api/me` | hosted |
| POST | `/api/progress/exercise` | both |
| POST | `/api/milestone` | both |
| POST | `/api/progress/merge` | hosted |
| GET | `/api/progress` | both |
| GET | `/api/onboarding` | both |
| GET/POST | `/api/portfolio`, `/api/portfolio.md`, `/api/certificate` | both |
| POST | `/api/review` | both |
| POST | `/api/analytics/event` | both |
| GET | `/api/analytics/friction` | both |
| GET | `/api/solutions/{exercise_id}` | both |
| POST | `/api/run`, `/api/scratch`, `/api/lint` | local only |
| GET | `/healthz` | both |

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
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # local exercise runner

pytest tests/test_app.py tests/test_frontend_assets.py tests/test_learning_features.py -q
python tests/test_exercises.py --skip-heavy
```

CI runs `tests/test_app.py`, `tests/test_frontend_assets.py`, the exercise harness (`--skip-heavy`), a hosted smoke check (`/api/run` must 404), and Terraform validate. `tests/test_exercises.py` is a script: do not collect it with a bare `pytest tests/`.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
