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

## Shipped features

| Feature | What it does |
|---|---|
| Curriculum dashboard | 10 stages, 34 projects, progress chips, collapsible stages |
| Project workspace | Brief, milestones, under the hood, interview Q&A, environment, exercises |
| Local runner | `/api/run`, `/api/lint`, optional `/api/scratch` in a sandboxed subprocess |
| Hosted Pyodide | Browser execution; `/api/run`, `/api/lint`, and `/api/scratch` return 404 |
| First-hour onboarding | Dashboard card into Task Forge / `tf-1` (`GET /api/onboarding`) |
| Resume learning | Browser resume state for the last project |
| Progressive stack | `stack_tier` chips and compose commands per project |
| Mentor debrief | Unlocks after 3 failed checks; no full solution dump |
| Review desk | Weak exercises and interview drills (`POST /api/review`) |
| Portfolio and certificate | Markdown export and honor-system certificate |
| Friction analytics | Event stream and drop-off ranking |
| Community solutions | Alternate solutions after a pass |
| Deep links | `?project=&exercise=` plus hosted `runtime: local` launch copy |
| GitHub OAuth | `/auth/login`, `/auth/callback`, `/auth/logout` in hosted mode |
| Anonymous hosted use | `localStorage` progress unless `ALLOW_ANONYMOUS=false` |
| Progress merge | `POST /api/progress/merge` folds anonymous ticks into an account |
| Rate limits and request ids | Write POSTs are limited per client IP; `X-Request-Id` on every response |
| Health | `/healthz` |

## API routes

| Method | Path | Mode |
|--------|------|------|
| GET | `/`, `/static/*` | both |
| GET | `/healthz` | both |
| GET | `/api/docs` | both |
| GET | `/api/curriculum` | both |
| GET | `/api/project/{pid}` | both |
| GET | `/api/me` | hosted |
| GET | `/api/progress` | both |
| GET | `/api/onboarding` | both |
| POST | `/api/progress/exercise` | both (hosted records a browser pass; local can only clear) |
| POST | `/api/milestone` | both |
| POST | `/api/progress/merge` | hosted |
| GET/POST | `/api/portfolio`, `/api/portfolio.md`, `/api/certificate` | both |
| POST | `/api/analytics/event` | both |
| GET | `/api/analytics/friction` | both |
| POST | `/api/review` | both |
| GET/POST | `/api/solutions/{exercise_id}` | both |
| POST | `/api/run`, `/api/lint`, `/api/scratch` | local only |
| GET | `/auth/login`, `/auth/callback` | hosted |
| GET/POST | `/auth/logout` | hosted |

JSON bodies on merge, review, analytics, portfolio, certificate, and solutions
are capped at 200 KB. Analytics `meta` keeps only short scalar fields.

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

pytest tests/test_app.py tests/test_learning_features.py tests/test_frontend_assets.py -q
python tests/test_exercises.py --skip-heavy
```

CI (GitHub Actions) runs unit tests, learning-feature tests, the frontend
selector contract, the exercise harness (skipping heavy Spark), a hosted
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
