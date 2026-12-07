"""Unit/API tests for auth helpers, progress sanitization, mode gating, rate limit."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from itsdangerous import URLSafeTimedSerializer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "tests"))


@pytest.fixture()
def local_client(monkeypatch, tmp_path):
    monkeypatch.setenv("PYFORGE_MODE", "local")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("RATE_LIMIT_WRITES_PER_MINUTE", "1000")
    # Reload config + app modules with local mode.
    for mod in list(sys.modules):
        if mod in {
            "config", "main", "store", "auth", "ratelimit", "progress_keys",
            "runner", "curriculum",
        } or mod.startswith("curriculum_") or mod.startswith("enrichment"):
            del sys.modules[mod]
    import config  # noqa: F401
    import store as store_mod
    from store import LocalJsonStore

    import main as main_mod

    main_mod.app.state.store = LocalJsonStore(tmp_path / "progress.json")
    main_mod.app.state.limiter = __import__("ratelimit").RateLimiter(
        path=tmp_path / "rl.sqlite3", limit=1000
    )
    with TestClient(main_mod.app) as client:
        yield client


@pytest.fixture()
def hosted_client(monkeypatch, tmp_path):
    monkeypatch.setenv("PYFORGE_MODE", "hosted")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-unit-tests")
    monkeypatch.setenv("ALLOW_ANONYMOUS", "true")
    monkeypatch.setenv("TRUST_PROXY", "true")
    monkeypatch.setenv("RATE_LIMIT_WRITES_PER_MINUTE", "1000")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("GITHUB_CLIENT_ID", raising=False)
    monkeypatch.delenv("GITHUB_CLIENT_SECRET", raising=False)
    for mod in list(sys.modules):
        if mod in {
            "config", "main", "store", "auth", "ratelimit", "progress_keys",
        } or mod.startswith("curriculum_") or mod.startswith("enrichment") \
                or mod == "curriculum":
            del sys.modules[mod]
    import main as main_mod

    main_mod.app.state.store = None
    main_mod.app.state.limiter = __import__("ratelimit").RateLimiter(
        path=tmp_path / "rl.sqlite3", limit=1000
    )
    with TestClient(main_mod.app) as client:
        yield client, main_mod


def test_healthz_local(local_client):
    r = local_client.get("/healthz")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["mode"] == "local"
    assert body["projects"] >= 1
    assert "X-Request-Id" in r.headers


def test_run_endpoint_local(local_client):
    # Pick a trivial known exercise if present.
    cur = local_client.get("/api/curriculum").json()
    pid = cur["projects"][0]["id"]
    detail = local_client.get(f"/api/project/{pid}").json()
    ex = detail["project"]["exercises"][0]
    # Starter often fails; just ensure endpoint exists and returns structured result.
    r = local_client.post(
        "/api/run",
        json={"project_id": pid, "exercise_id": ex["id"], "code": ex["starter_code"]},
    )
    assert r.status_code == 200
    assert "passed" in r.json()


def test_failed_rerun_keeps_a_recorded_pass(local_client, monkeypatch):
    import main as main_mod

    def failed_run(user_code, check_code, heavy=False):
        return {"passed": False, "output": "", "error": "nope", "timed_out": False}

    monkeypatch.setattr(main_mod, "run_exercise", failed_run)
    cur = local_client.get("/api/curriculum").json()
    pid = cur["projects"][0]["id"]
    detail = local_client.get(f"/api/project/{pid}").json()
    exercise_id = detail["project"]["exercises"][0]["id"]
    main_mod.app.state.store.set_exercise(None, exercise_id, True)
    response = local_client.post(
        "/api/run",
        json={"project_id": pid, "exercise_id": exercise_id, "code": "x = 1"},
    )
    assert response.status_code == 200
    assert response.json()["passed"] is False
    progress = local_client.get("/api/progress").json()
    assert progress["exercises"].get(exercise_id) is True


def test_passing_run_records_the_exercise(local_client, monkeypatch):
    import main as main_mod

    def passed_run(user_code, check_code, heavy=False):
        return {"passed": True, "output": "ok", "error": "", "timed_out": False}

    monkeypatch.setattr(main_mod, "run_exercise", passed_run)
    cur = local_client.get("/api/curriculum").json()
    pid = cur["projects"][0]["id"]
    detail = local_client.get(f"/api/project/{pid}").json()
    exercise_id = detail["project"]["exercises"][0]["id"]
    response = local_client.post(
        "/api/run",
        json={"project_id": pid, "exercise_id": exercise_id, "code": "x = 1"},
    )
    assert response.status_code == 200
    assert response.json()["passed"] is True
    progress = local_client.get("/api/progress").json()
    assert progress["exercises"].get(exercise_id) is True


def test_run_rejects_oversized_submission(local_client):
    cur = local_client.get("/api/curriculum").json()
    pid = cur["projects"][0]["id"]
    detail = local_client.get(f"/api/project/{pid}").json()
    ex = detail["project"]["exercises"][0]
    r = local_client.post(
        "/api/run",
        json={"project_id": pid, "exercise_id": ex["id"], "code": "x" * 200_001},
    )
    assert r.status_code == 422


def test_anonymous_certificate_uses_posted_progress(hosted_client):
    client, _main = hosted_client
    from progress_keys import KNOWN_EXERCISE_IDS

    eid = next(iter(KNOWN_EXERCISE_IDS))
    empty = client.get("/api/certificate")
    assert empty.status_code == 200
    assert "0 exercises" in empty.text
    posted = client.post("/api/certificate", json={"progress": {"exercises": {eid: True}}})
    assert posted.status_code == 200
    assert "0 exercises" not in posted.text


def test_solution_query_flag_does_not_unlock(hosted_client):
    client, _main = hosted_client
    from progress_keys import KNOWN_EXERCISE_IDS

    eid = next(iter(KNOWN_EXERCISE_IDS))
    denied = client.get(f"/api/solutions/{eid}?passed=1")
    assert denied.status_code == 403
    allowed = client.post(
        f"/api/solutions/{eid}",
        json={"progress": {"exercises": {eid: True}}},
    )
    assert allowed.status_code == 200
    assert allowed.json()["unlocked"] is True


def test_run_absent_in_hosted(hosted_client):
    client, _ = hosted_client
    r = client.post("/api/run", json={"project_id": "x", "exercise_id": "y", "code": ""})
    assert r.status_code == 404


def test_curriculum_cache_headers_hosted(hosted_client):
    client, _ = hosted_client
    r = client.get("/api/curriculum")
    assert r.status_code == 200
    cache = r.headers.get("Cache-Control", "")
    assert "no-store" in cache
    assert "public" not in cache
    assert r.json()["progress_honor_system"] is True


def test_sanitize_progress_drops_unknown():
    from progress_keys import KNOWN_EXERCISE_IDS, sanitize_progress

    eid = next(iter(KNOWN_EXERCISE_IDS))
    clean = sanitize_progress({
        "exercises": {eid: True, "totally-fake": True},
        "milestones": {"no-such-project": [0], "task-forge": [0, 999]},
    })
    assert eid in clean["exercises"]
    assert "totally-fake" not in clean["exercises"]
    assert "no-such-project" not in clean["milestones"]
    # 999 is out of range for task-forge milestones
    assert 999 not in clean["milestones"].get("task-forge", [])


def test_atomic_json_store(tmp_path):
    from store import LocalJsonStore

    store = LocalJsonStore(tmp_path / "p.json")
    store.set_exercise(None, "ex-1", True)
    store.set_milestone(None, "proj", 0, True)
    data = store.get_progress()
    assert data["exercises"]["ex-1"] is True
    assert data["milestones"]["proj"] == [0]


def test_forwarded_for_uses_the_proxy_appended_hop(monkeypatch):
    import config
    from ratelimit import client_ip

    class Req:
        def __init__(self, headers, host):
            self.headers = headers
            self.client = type("Client", (), {"host": host})()

    spoofed = Req({"x-forwarded-for": "1.2.3.4, 10.1.1.8"}, "172.17.0.2")
    monkeypatch.setattr(config, "TRUST_PROXY", True)
    assert client_ip(spoofed) == "10.1.1.8"
    monkeypatch.setattr(config, "TRUST_PROXY", False)
    assert client_ip(spoofed) == "172.17.0.2"


def test_local_progress_post_cannot_award_a_pass(local_client):
    denied = local_client.post(
        "/api/progress/exercise",
        json={"exercise_id": "tf-1", "passed": True},
    )
    assert denied.status_code == 400
    cleared = local_client.post(
        "/api/progress/exercise",
        json={"exercise_id": "tf-1", "passed": False},
    )
    assert cleared.status_code == 200
    portfolio = local_client.get("/api/portfolio").json()
    assert portfolio["stats"]["exercises_done"] == 0


def test_rate_limiter_blocks(tmp_path):
    from ratelimit import RateLimiter

    rl = RateLimiter(path=tmp_path / "rl.sqlite3", limit=2)
    assert rl.allow("1.2.3.4")
    assert rl.allow("1.2.3.4")
    assert not rl.allow("1.2.3.4")
    assert rl.allow("9.9.9.9")


def test_safe_next_path_rejects_open_redirects(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "unit-test-secret")
    for mod in ("config", "auth"):
        sys.modules.pop(mod, None)
    import auth

    assert auth.safe_next_path("/projects/task-forge") == "/projects/task-forge"
    assert auth.safe_next_path("//evil.example/phish") == "/"
    assert auth.safe_next_path("/\\evil.example") == "/"
    assert auth.safe_next_path("https://evil.example") == "/"
    assert auth.safe_next_path("projects") == "/"


def test_oauth_state_cookie_blocks_a_foreign_callback(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "unit-test-secret")
    monkeypatch.setenv("GITHUB_CLIENT_ID", "cid")
    monkeypatch.setenv("GITHUB_CLIENT_SECRET", "csecret")
    monkeypatch.setenv("PYFORGE_MODE", "hosted")
    monkeypatch.setenv("BASE_URL", "http://localhost:8000")
    for mod in ("config", "auth"):
        sys.modules.pop(mod, None)
    import auth
    from fastapi import FastAPI
    from urllib.parse import parse_qs, urlparse

    app = FastAPI()
    app.include_router(auth.router)
    app.state.store = None
    with TestClient(app, follow_redirects=False) as starter:
        started = starter.get("/auth/login")
        assert started.status_code == 307
        assert auth.OAUTH_STATE_COOKIE in started.cookies
        query = parse_qs(urlparse(started.headers["location"]).query)
        state = query["state"][0]
    with TestClient(app, follow_redirects=False) as victim:
        rejected = victim.get("/auth/callback", params={"code": "attacker-code", "state": state})
        assert rejected.status_code == 400
        assert "pyforge_session" not in rejected.cookies


def test_session_cookie_roundtrip(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "unit-test-secret")
    for mod in ("config", "auth"):
        sys.modules.pop(mod, None)
    import config
    import auth

    signer = URLSafeTimedSerializer(config.SECRET_KEY, salt="pyforge-session")
    raw = signer.dumps({"uid": 42})

    class FakeReq:
        cookies = {config.SESSION_COOKIE: raw}

    assert auth.current_user_id(FakeReq()) == 42

    class BadReq:
        cookies = {config.SESSION_COOKIE: raw + "tampered"}

    assert auth.current_user_id(BadReq()) is None


def test_allow_anonymous_false_blocks_api(monkeypatch, tmp_path):
    monkeypatch.setenv("PYFORGE_MODE", "hosted")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-unit-tests")
    monkeypatch.setenv("ALLOW_ANONYMOUS", "false")
    monkeypatch.setenv("RATE_LIMIT_WRITES_PER_MINUTE", "1000")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    for mod in list(sys.modules):
        if mod in {"config", "main", "store", "auth", "ratelimit", "progress_keys", "curriculum"} \
                or mod.startswith("curriculum_") or mod.startswith("enrichment"):
            del sys.modules[mod]
    import main as main_mod

    main_mod.app.state.store = None
    main_mod.app.state.limiter = __import__("ratelimit").RateLimiter(
        path=tmp_path / "rl.sqlite3", limit=1000
    )
    with TestClient(main_mod.app, follow_redirects=False) as client:
        r = client.get("/api/curriculum")
        assert r.status_code == 401


def test_curriculum_integrity():
    """Every exercise has enrichment fields; every project has interview Q&A."""
    from curriculum import PROJECTS

    missing_enrich = []
    missing_iv = []
    for p in PROJECTS:
        if not p.get("interview"):
            missing_iv.append(p["id"])
        for ex in p["exercises"]:
            if not ex.get("refresher") or not ex.get("hints") or not ex.get("objectives"):
                missing_enrich.append(ex["id"])
    assert not missing_iv, f"projects missing interview: {missing_iv}"
    assert not missing_enrich, f"exercises missing enrichment: {missing_enrich}"
