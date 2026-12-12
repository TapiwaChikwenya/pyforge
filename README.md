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

## Shipped features

| Feature | What it does |
|---------|----------------|
| Local sandbox | `POST /api/run` executes a project exercise and records a pass only when the checks succeed. |
| Hosted Pyodide | Learner code runs in the browser. The server does not re-execute it. Pin stays `v314.0.3` until `tests/pyodide/run_compat.py` is re-run. Stable upstream on 2026-12-12 is still 314.0.8 (13 Nov 2026). 315.0.0a3 is a pre-release. |
| Curriculum | 34 projects, 10 stages, 85 exercises. `GET /api/curriculum` returns the catalog plus the caller's progress. Anonymous hosted progress stays in the browser. |
| First-hour onboarding | Dashboard card opens Task Forge / `tf-1`. |
| Mentor | Unlocks after 3 failed checks. It does not dump the reference solution. |
| Review desk | Weak exercises (2 or more fails) sort first. A pass with a known timestamp is due after 14 days and sorts ahead of new interview drills. A pass with no timestamp is not queued. |
| Portfolio | Markdown artifact from progress. Hosted checkmarks are an honor system. |
| Friction analytics | Event stream and drop-off ranking. |
| Community solutions | Alternate solutions after a stored pass. `?passed=1` does not unlock them. |
| GitHub sign-in | Optional hosted accounts. Progress for a signed-in user is stored in Postgres. |

Details: [docs/LEARNING_FEATURES.md](docs/LEARNING_FEATURES.md).

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
