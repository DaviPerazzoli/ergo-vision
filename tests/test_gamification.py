from datetime import date, datetime, timedelta

from ergovision.gamification.rules import (
    DayStats,
    apply_streak,
    compute_score,
    meta_atingida,
    recompute_user,
)
from ergovision.storage.db import Store


def test_score_penalty_and_cap():
    assert compute_score(80, 2) == 76
    assert compute_score(80, 40) == 50
    assert compute_score(10, 0) == 10
    assert compute_score(100, 0) == 100


def test_meta_needs_pct_and_minutes():
    assert meta_atingida(70, 30) is True
    assert meta_atingida(69.9, 40) is False
    assert meta_atingida(90, 29) is False


def test_gap_day_does_not_break_or_grow_streak():
    days = [
        DayStats(date(2026, 11, 2), 40 * 60, 40 * 60, 32 * 60),
        DayStats(date(2026, 11, 3), 10 * 60, 10 * 60, 9 * 60),
        DayStats(date(2026, 11, 4), 40 * 60, 40 * 60, 20 * 60),
    ]
    scored = apply_streak(days)
    assert [item.streak_after for item in scored] == [1, 1, 0]
    assert scored[1].meta is False
    assert scored[2].meta is False


def test_five_meta_days_award_badges(tmp_path):
    store = Store(tmp_path / "t.db")
    user_id = int(store.user_by_slug("davi")["id"])
    start = date(2026, 11, 2)
    for offset in range(5):
        day = start + timedelta(days=offset)
        session = store.start_session(user_id, "live", f"{day.isoformat()}T09:00:00")
        store.upsert_minute(
            session,
            {
                "minute_start": f"{day.isoformat()}T09:00",
                "seconds_monitored": 40 * 60,
                "seconds_pose_valid": 40 * 60,
                "seconds_good_overall": 32 * 60,
                "seconds_bad_head_lateral": 0,
                "seconds_bad_forward_lean": 0,
                "seconds_bad_shoulder_asymmetry": 0,
                "seconds_bad_shoulder_elevation": 0,
                "seconds_bad_proximity": 0,
                "avg_head_lateral_deg": 10,
                "avg_forward_lean_delta_deg": 2,
                "avg_shoulder_asymmetry_deg": 1,
                "avg_ear_shoulder_ratio": 0.7,
                "avg_proximity_ratio": 1.0,
                "alerts_started": 0,
            },
        )
        store.end_session(session, f"{day.isoformat()}T12:00:00")
    scored = recompute_user(store.conn, user_id, datetime(2026, 11, 6, 18, 0, 0))
    assert scored[-1].streak_after == 5
    badges = {
        row["badge_id"]
        for row in store.conn.execute("SELECT badge_id FROM badges_earned WHERE user_id = ?", (user_id,))
    }
    assert badges == {"first_session", "no_proximity_day", "streak_5"}
    store.close()
