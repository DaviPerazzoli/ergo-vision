from datetime import datetime, timedelta

from ergovision.analysis.bucket import MinuteBucket
from ergovision.analysis.metrics import FrameMetrics
from ergovision.analysis.persistence import AlertEnd, AlertStart, PersistenceTracker


def t(seconds: int) -> datetime:
    return datetime(2026, 11, 15, 12, 0, 0) + timedelta(seconds=seconds)


def test_alert_starts_at_10s_and_duration_includes_them():
    tracker = PersistenceTracker()
    assert tracker.update("head_lateral", True, t(0)) is None
    assert tracker.update("head_lateral", True, t(9)) is None
    started = tracker.update("head_lateral", True, t(10))
    assert isinstance(started, AlertStart)
    assert started.started_at == t(10)
    ended = tracker.update("head_lateral", False, t(25))
    assert isinstance(ended, AlertEnd)
    assert ended.duration_s == 25


def test_short_event_does_not_alert():
    tracker = PersistenceTracker()
    tracker.update("shoulder_asymmetry", True, t(0))
    assert tracker.update("shoulder_asymmetry", False, t(9)) is None


def test_invalid_pose_resets_timer():
    tracker = PersistenceTracker()
    tracker.update("forward_lean", True, t(0))
    assert tracker.update("forward_lean", None, t(6)) is None
    tracker.update("forward_lean", True, t(6))
    assert tracker.update("forward_lean", True, t(15)) is None
    started = tracker.update("forward_lean", True, t(16))
    assert isinstance(started, AlertStart)


def test_anomalies_are_independent():
    tracker = PersistenceTracker()
    tracker.update("head_lateral", True, t(0))
    tracker.update("shoulder_elevation", True, t(8))
    assert isinstance(tracker.update("head_lateral", True, t(10)), AlertStart)
    assert tracker.update("shoulder_elevation", True, t(10)) is None


def _frame(
    pose_valid=True,
    lateral=10.0,
    lean_delta=None,
    asym=2.0,
    elev=0.7,
    prox=1.0,
    lateral_bad=False,
    lean_bad=None,
    asym_bad=False,
    elev_bad=None,
    prox_bad=False,
):
    return FrameMetrics(
        pose_valid=pose_valid,
        head_lateral_deg=lateral if pose_valid else None,
        forward_lean_deg=None if lean_delta is None else 10.0,
        forward_lean_delta_deg=lean_delta,
        shoulder_asymmetry_deg=asym if pose_valid else None,
        ear_shoulder_ratio=elev if pose_valid else None,
        proximity_scale=100 if pose_valid else None,
        proximity_ratio=prox if pose_valid else None,
        head_lateral_bad=lateral_bad if pose_valid else None,
        forward_lean_bad=lean_bad,
        shoulder_asymmetry_bad=asym_bad if pose_valid else None,
        shoulder_elevation_bad=elev_bad,
        proximity_bad=prox_bad if pose_valid else None,
    )


def test_minute_bucket_splits_good_and_bad():
    bucket = MinuteBucket("2026-11-15T12:00")
    good = _frame()
    bad = _frame(lateral=30, lateral_bad=True, lean_delta=20, lean_bad=True)
    invalid = _frame(pose_valid=False)
    bucket.add(10, good)
    bucket.add(5, bad)
    bucket.add(3, invalid)
    row = bucket.as_row()
    assert row["seconds_monitored"] == 18
    assert row["seconds_pose_valid"] == 15
    assert row["seconds_good_overall"] == 10
    assert row["seconds_bad_head_lateral"] == 5
    assert row["seconds_bad_forward_lean"] == 5
    assert row["avg_head_lateral_deg"] == (10 * 10 + 30 * 5) / 15
