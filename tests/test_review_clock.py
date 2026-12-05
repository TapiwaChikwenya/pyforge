"""Review timestamps from the browser must not 500 the queue."""

from datetime import datetime, timedelta, timezone

from review import build_review_queue


def _progress(exercise_id: str) -> dict:
    return {"exercises": {exercise_id: True}, "milestones": {}}


def test_naive_iso_timestamp_is_utc_and_does_not_raise():
    now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
    passed = (now - timedelta(days=20)).replace(tzinfo=None).isoformat()
    items = build_review_queue(
        _progress("tf-1"),
        {"exercise_passed_at": {"tf-1": passed}, "exercise_fails": {}, "interview_reviewed_at": {}},
        now=now,
        limit=200,
    )
    reviews = [item for item in items if item.get("exercise_id") == "tf-1" and item["kind"] == "exercise_review"]
    assert reviews
    assert "20d" in reviews[0]["reason"]


def test_millisecond_epoch_is_not_an_overflow():
    now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
    passed_ms = int((now - timedelta(days=21)).timestamp() * 1000)
    items = build_review_queue(
        _progress("tf-1"),
        {
            "exercise_passed_at": {"tf-1": passed_ms},
            "exercise_fails": {},
            "interview_reviewed_at": {},
        },
        now=now,
        limit=200,
    )
    assert any(item.get("exercise_id") == "tf-1" and item["kind"] == "exercise_review" for item in items)


def test_future_pass_is_not_due():
    now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
    future = (now + timedelta(days=3)).isoformat()
    items = build_review_queue(
        _progress("tf-1"),
        {"exercise_passed_at": {"tf-1": future}},
        now=now,
        limit=200,
    )
    assert not any(
        item.get("exercise_id") == "tf-1" and item["kind"] == "exercise_review" for item in items
    )
