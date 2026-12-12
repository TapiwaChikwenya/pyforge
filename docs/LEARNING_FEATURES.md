# Learning features

Product features that improve onboarding, retention, and completion proof.

## Purpose

Turn the curriculum into a path people finish: guided first hour, progressive
infra unlock, mentor debriefs, spaced review, portfolio artifacts, friction
analytics, gated community solutions, and local deep-links for JVM exercises.

## Scope

| # | Feature | Surfaces |
|---|---------|----------|
| 1 | Completion artifacts | Portfolio README + honor-system certificate |
| 2 | First-hour onboarding | Dashboard card → Task Forge / `tf-1` |
| 3 | Progressive stack unlock | `stack_tier` chips + project banner + Environment tab |
| 4 | Mentor mode | Unlocks after 3 failed checks; no full solution dump |
| 5 | Spaced review | Review desk — weak exercises + weekly interview drills |
| 7 | Local deep links | Hosted `runtime: local` exercises copyable launch script |
| 8 | Friction analytics | Event stream + drop-off ranking |
| 9 | Community solutions | Alternate solutions after pass |

## Inputs / outputs

| Input | Output |
|-------|--------|
| Progress + optional review_state | Portfolio markdown, review queue |
| `exercise_fail` ×3 | Mentor walkthrough panel |
| Passed exercise id | Community solutions JSON |
| Analytics events | Friction report rows |

## Dependencies

Curriculum assembly (`mentor_debrief`, `stack_tier`, `local_launch`),
`analytics_store` JSON file, browser `localStorage` for review/fail counts.

## Functional flow

```mermaid
flowchart TD
  Dash[Dashboard] --> Onboard[First hour CTA]
  Onboard --> TF[Task Forge / tf-1]
  Dash --> Review[Review desk]
  Dash --> Portfolio[Portfolio / certificate]
  Dash --> Friction[Friction report]
  Ex[Exercise run] -->|fail| Fails[fail counter]
  Fails -->|>=3| Mentor[Mentor debrief]
  Ex -->|pass| Sol[Community solutions]
  Ex --> Analytics[analytics events]
  HostedLocal[runtime local on hosted] --> DeepLink[Copy compose + localhost URL]
```

## Failure paths

| Case | Behaviour |
|------|-----------|
| Solutions before pass | HTTP 403 |
| Pass with no timestamp | Not queued for spaced review. A missing time is not treated as 14 days ago. |
| Weak exercise vs new interviews | An exercise with 2 or more failed checks sorts first. A pass that is 14 or more days old, and has a stored timestamp, sorts ahead of never-reviewed interview drills. The default 12-item desk is not filled only by new questions. |
| Failed re-run after a pass | Checkmark stays. The result panel still shows the error. A pass is recorded only from a successful local `/api/run` or, on hosted, from the browser honor system. |
| Empty analytics | Friction table shows empty state |
| Anonymous hosted portfolio | POST `/api/portfolio` with localStorage progress |

## Security considerations

- Certificate and portfolio are explicitly honor-system on hosted mode.
- Community solutions require a stored pass, or a POST of sanitized anonymous local progress. `?passed=1` does not unlock them.
- Mentor debrief never includes reference solution source.

## Performance considerations

- Analytics capped at last 5000 events on disk.
- Review queue computed in-process from curriculum (no heavy queries).

## Troubleshooting

| Symptom | Check |
|---------|-------|
| No onboarding card | `localStorage.pyforge_onboarding_v1 === '1'` — clear it |
| Mentor never unlocks | Fail the check 3 times (not syntax-only editor edits) |
| Friction empty | Run exercises; events write to `app/data/analytics.json` |
| Solutions 403 | Pass the exercise first |

## Test commands

```bash
pytest tests/test_learning_features.py -q
```
