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

## Hosted progress trust

In hosted mode, exercise passes are **browser-verified** (honor system). The
server validates known exercise IDs and requires sign-in for cross-device
storage; it does **not** re-execute checks. Do not use checkmarks as
certificates or leaderboard proof without a separate proctoring layer.
Local mode records a pass only when `/api/run` checks succeed.
Details: [DEPLOY.md](DEPLOY.md).

## Feature index

Checked against `app/main.py`, `app/static/features.js`, and the curriculum
modules on 2026-12-08. Counts in the header (34 projects, 10 stages, 85
exercises) come from those modules.

| Feature | Where | What it does |
|---|---|---|
| Curriculum | both | `GET /api/curriculum` and `GET /api/project/{id}`. 10 stages. |
| Local runner | local | `POST /api/run` runs the exercise check in a scrubbed subprocess. `HOME`, `TMP`, and `USERPROFILE` point at the work directory. Hosted mode does not mount this route. |
| Lint and scratch | local | `POST /api/lint` and `POST /api/scratch`. |
| Browser runtime | hosted | Pyodide from the CDN pin in the app (v314.0.3). Stable upstream is [314.0.8](https://pyodide.org/en/stable/project/changelog.html) (2026-11-13). [315.0.0a3](https://github.com/pyodide/pyodide/releases/tag/315.0.0a3) (2026-12-02) is a pre-release. The pin stays until `tests/pyodide/run_compat.py` is run against a newer build. Two Spark exercises stay on the JVM. |
| Progress | both | Local: JSON file after a successful `/api/run`. Hosted signed-in: Postgres. Hosted anonymous: `localStorage`, merged with `POST /api/progress/merge`. |
| Milestones | both | `POST /api/milestone`. Hosted does not re-check them. |
| First hour | both | `GET /api/onboarding`. The dashboard card opens Task Forge exercise `tf-1`. |
| Resume | browser | `ResumeState` in `localStorage` (`pyforge_resume_v1`). The hero button reopens the last project. |
| Stack tiers | both | Environment tab shows the compose profiles the project needs (`db`, `spark`, `airflow`). |
| Mentor | both | After 3 failed checks, a debrief. It does not include the reference solution. |
| Spaced review | both | `POST /api/review`. Weak exercises and weekly interview drills. |
| Portfolio and certificate | both | `GET/POST /api/portfolio`, `/api/portfolio.md`, and `/api/certificate`. Hosted passes are an honor system. Display names are escaped in the certificate. |
| Community solutions | both | `GET/POST /api/solutions/{exercise_id}` after a recorded pass. `?passed=1` does not unlock them. |
| Friction report | both | `POST /api/analytics/event` and `GET /api/analytics/friction`. Events land in `app/data/analytics.json`. On a hosted server that file is every visitor, not one browser. |
| GitHub sign-in | hosted | `/auth/login`, `/auth/callback`, `/auth/logout`. Optional. Session cookie is signed, HttpOnly. |
| Health | both | `GET /healthz`. |
| Rate limit | hosted | Shared SQLite budget. With `TRUST_PROXY`, the limiter uses the rightmost `X-Forwarded-For` hop. Leave `TRUST_PROXY` off unless the app is reachable only through one reverse proxy. |
| AWS | hosted | Terraform under `infra/terraform/` after a Route 53 domain. See [AWS.md](AWS.md). |

The app image pins `scikit-learn==1.9.0` (`app/requirements.txt`). The optional Jupyter extra in `pyproject.toml` still pins `scikit-learn==1.5.1`. Stage 9 notebook results can differ from the app container until those pins match. Dependabot bumps are not applied from this scan.

## License

MIT — see [LICENSE](LICENSE).
