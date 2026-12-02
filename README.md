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

## Features

| Feature | Where it runs | What it does |
|---|---|---|
| Curriculum | both | 10 stages, 34 projects, 85 exercises, interview questions on each project |
| Local runner | local | `POST /api/run` executes checks in a sandbox. `HOME`, `TMP`, and `USERPROFILE` point at the work directory. A failed re-run does not clear a pass already recorded. |
| Lint and scratch | local | `/api/lint` and `/api/scratch`. Hosted mode returns 404 for `/api/run`. |
| Browser runtime | hosted | Pyodide from `PYODIDE_INDEX_URL`, default `https://cdn.jsdelivr.net/pyodide/v314.0.3/full/`. Two Spark exercises stay local because they need a JVM. |
| Progress | both | Local: JSON file written only after a successful `/api/run`. Hosted signed-in: Postgres. Hosted anonymous: `localStorage`, merged on sign-in when anonymous progress is allowed. |
| Milestones | both | Toggles the learner marks. Hosted does not re-check them. |
| First hour | both | Dashboard card opens Task Forge exercise `tf-1`. |
| Stack tiers | both | Environment tab shows the compose profiles (`db`, `spark`, `airflow`) the project needs. |
| Mentor | both | After 3 failed checks, a debrief. It does not include the reference solution. |
| Spaced review | both | Review desk of weak exercises and weekly interview drills. |
| Portfolio and certificate | both | Markdown download and HTML certificate. Hosted passes are an honor system, not a credential. Display names are escaped. |
| Community solutions | both | Alternate solutions after a recorded pass. `?passed=1` does not unlock them. |
| Friction report | both | Event counts in `app/data/analytics.json`. On hosted, the report is every event on that server, not one browser. |
| GitHub sign-in | hosted | Optional OAuth. The header escapes the login and only accepts an `https` avatar. |
| Rate limit | hosted | Write limit. With `TRUST_PROXY`, the limiter uses the rightmost `X-Forwarded-For` hop. Leave `TRUST_PROXY` off unless the app is reachable only through one reverse proxy. |
| AWS | hosted | Terraform under `infra/terraform/` after a Route 53 domain. See [AWS.md](AWS.md). |

The app image pins `scikit-learn==1.9.0`. The optional Jupyter image and the `local` extra in `pyproject.toml` still pin `1.5.1`. Stage 9 notebook results can differ from the app container until those pins match.

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
