"""The README feature index has to name the routes the app actually serves."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_lists_shipped_routes_and_pins():
    for needle in (
        "/api/curriculum",
        "/api/project/{id}",
        "/api/run",
        "/api/lint",
        "/api/scratch",
        "/api/milestone",
        "/api/progress/merge",
        "/api/onboarding",
        "/api/review",
        "/api/portfolio",
        "/api/certificate",
        "/api/solutions/{exercise_id}",
        "/api/analytics/friction",
        "/auth/login",
        "/healthz",
        "pyforge_resume_v1",
        "v314.0.3",
        "314.0.8",
        "scikit-learn==1.9.0",
        "scikit-learn==1.5.1",
        "honor system",
    ):
        assert needle in README, needle
