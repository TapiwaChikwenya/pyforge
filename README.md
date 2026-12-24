# PyForge

Project-based learning platform: **Python → algorithms → SQL/NoSQL → ETL → Spark → Airflow → AI**.

34 projects · 10 stages · 85 exercises. Dual runtime:

| Mode | Who | Code execution | Progress |
|------|-----|----------------|----------|
| **local** (default) | you, on your machine | sandboxed server subprocess | JSON file |
| **hosted** | public site | browser via [Pyodide](https://pyodide.org) v314.0.3 — server never runs learner code | Postgres (signed-in) / `localStorage` (anonymous) |

## Features

- Dashboard with stage layout, progress counts, and first-hour onboarding
- Per-project exercises, hints, refreshers, interview drills, and Environment tab
- Local `/api/run` sandbox and `/api/lint`; hosted Pyodide in the browser
- Scratch pad and mentor debrief after repeated failed checks
- Spaced review desk for weak exercises and weekly interview questions
- Honor-system portfolio markdown and certificate
- Community solutions unlocked only after a recorded pass
- Friction analytics from exercise open/fail/pass events
- Progressive stack unlock: light → db → spark → airflow
- Hosted GitHub OAuth, anonymous local progress, and merge-on-sign-in
- Rate limits, CSP, request IDs, and `/healthz` readiness

## API routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/curriculum` | projects, stages, progress, mode, user |
| GET | `/api/project/{pid}` | one project with exercises and interview Q&A |
| GET | `/api/me` | current hosted user |
| POST | `/api/progress/exercise` | record or clear a pass |
| POST | `/api/milestone` | toggle a milestone |
| POST | `/api/progress/merge` | fold anonymous progress into an account |
| GET | `/api/progress` | current progress document |
| GET | `/api/onboarding` | first-hour task |
| POST | `/api/analytics/event` | learning analytics event |
| GET | `/api/analytics/friction` | drop-off ranking |
| POST | `/api/review` | spaced review queue |
| GET/POST | `/api/portfolio` | portfolio JSON / markdown source |
| GET/POST | `/api/portfolio.md` | download portfolio markdown |
| GET/POST | `/api/certificate` | honor-system certificate HTML |
| GET/POST | `/api/solutions/{exercise_id}` | community solutions after a pass |
| POST | `/api/run` | local sandboxed execution only |
| POST | `/api/scratch` | local scratch evaluation |
| POST | `/api/lint` | local pyflakes |
| GET | `/healthz` | liveness; hosted returns 503 if Postgres is missing or down |
| GET/POST | `/auth/login`, `/auth/callback`, `/auth/logout` | hosted GitHub sign-in |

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
| [docs/UI_EXPLORATION.md](docs/UI_EXPLORATION.md) | UI exploration notes |
| [infra/terraform/README.md](infra/terraform/README.md) | AWS deploy after a Route 53 domain |

## Develop / test

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r app/requirements-hosted.txt
pip install pytest httpx
pip install -r app/requirements.txt   # only if you need the local exercise runner

pytest tests/test_app.py tests/test_learning_features.py tests/test_frontend_assets.py -q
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
Hosted `/healthz` returns 503 when `DATABASE_URL` is missing or Postgres
does not answer.
Details: [DEPLOY.md](DEPLOY.md).

## License

MIT — see [LICENSE](LICENSE).
