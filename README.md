# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

## Shipped features

| Feature | Where it lives | What it does |
|---------|----------------|--------------|
| Curriculum | `/` and `/api/curriculum` | 10 stages, 34 projects, 85 exercises |
| Local runner | `POST /api/run` | Sandboxed subprocess. A pass is recorded only when checks succeed, and a later failure keeps the checkmark |
| Hosted runner | Pyodide in the browser | The server does not execute learner code. Checkmarks are an honor system |
| Anonymous progress | `localStorage` key `pyforge_progress_v1` | Only boolean `true` counts as a pass. The strings `"false"` and `"true"` do not. A corrupt blob is copied to `pyforge_progress_v1_corrupt` and is not overwritten in place |
| Signed-in progress | Postgres | `POST /api/progress/exercise` and `POST /api/progress/merge`. Merge runs the same allow-list as the portfolio |
| Milestones | Project page | Self-reported. Hosted milestones are not re-checked |
| First hour | Dashboard card | Opens Task Forge / `tf-1` |
| Mentor | Exercise panel | Unlocks after 3 failed checks. Does not include the reference solution |
| Review desk | Dashboard | Weak exercises plus weekly interview drills |
| Portfolio and certificate | `/api/portfolio` | Markdown export and an honor-system certificate. Not a proctored credential |
| Community solutions | `/api/solutions/{id}` | Unlocked after a pass. `?passed=1` does not unlock them |
| Friction report | `/api/analytics/friction` | Server-wide drop-off counts, last 5000 events |
| Local-only exercises | Environment tab | Hosted mode copies a launch script. Spark, Airflow, and the database profiles do not run in the browser |
| Lint | `POST /api/lint` or in-browser on hosted | Syntax plus pyflakes |

Details: [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md). Hosted passes are not certificates. The Pyodide pin stays on v314.0.3 until `tests/pyodide/run_compat.py` is run against a newer CDN.

## Runtimes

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

pytest tests/test_app.py -q
python tests/test_exercises.py --skip-heavy
```

CI (GitHub Actions) runs unit tests, the exercise harness (skipping heavy Spark),
a hosted smoke check (`/api/run` must 404), and Terraform validate.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
