from datetime import datetime, timedelta

from ergovision.analysis.metrics import FrameMetrics
from ergovision.analysis.bucket import MinuteBucket
from ergovision.analysis.persistence import AlertEnd, AlertStart, PersistenceTracker


def t(seconds: int) -> datetime:
    return datetime(2026, 11, 15, 12, 0, 0) + timedelta(seconds=seconds)


def test_alert_starts_at_10s_and_duration_includes_them():
    tracker = PersistenceTracker()
    assert tracker.update("neck", True, t(0)) is None
    assert tracker.update("neck", True, t(9)) is None
    started = tracker.update("neck", True, t(10))
    assert isinstance(started, AlertStart)
    assert started.started_at == t(10)
    ended = tracker.update("neck", False, t(25))
    assert isinstance(ended, AlertEnd)
    assert ended.duration_s == 25


def test_short_event_does_not_alert():
    tracker = PersistenceTracker()
    tracker.update("shoulders", True, t(0))
    assert tracker.update("shoulders", False, t(9)) is None


def test_invalid_pose_resets_timer():
    tracker = PersistenceTracker()
    tracker.update("neck", True, t(0))
    assert tracker.update("neck", None, t(6)) is None
    tracker.update("neck", True, t(6))
    assert tracker.update("neck", True, t(15)) is None
    started = tracker.update("neck", True, t(16))
    assert isinstance(started, AlertStart)


def test_anomalies_are_independent():
    tracker = PersistenceTracker()
    tracker.update("neck", True, t(0))
    tracker.update("shoulders", True, t(8))
    assert isinstance(tracker.update("neck", True, t(10)), AlertStart)
    assert tracker.update("shoulders", True, t(10)) is None


def test_minute_bucket_splits_good_and_bad():
    bucket = MinuteBucket("2026-11-15T12:00")
    good = FrameMetrics(True, 10, 2, 100, 1.0, False, False, False)
    bad = FrameMetrics(True, 30, 2, 100, 1.0, True, False, False)
    invalid = FrameMetrics(False, None, None, None, None, None, None, None)
    bucket.add(10, good)
    bucket.add(5, bad)
    bucket.add(3, invalid)
    row = bucket.as_row()
    assert row["seconds_monitored"] == 18
    assert row["seconds_pose_valid"] == 15
    assert row["seconds_good_overall"] == 10
    assert row["seconds_bad_neck"] == 5
    assert row["avg_neck_angle"] == (10 * 10 + 30 * 5) / 15
