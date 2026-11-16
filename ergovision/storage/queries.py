import sqlite3
from datetime import date, timedelta

from ergovision.gamification.rules import (
    BADGE_LABELS,
    apply_streak,
    current_streak,
    load_day_stats,
    weighted_score,
)


def period_bounds(period: str, today: date, earliest: date | None) -> tuple[date, date]:
    if period == "today":
        return today, today
    if period == "week":
        return today - timedelta(days=6), today
    if period == "months":
        month_start = today.replace(day=1)
        start = min(earliest, month_start) if earliest else month_start
        return start, today
    raise ValueError(period)


def earliest_day(conn: sqlite3.Connection, user_id: int) -> date | None:
    row = conn.execute(
        """
        SELECT MIN(substr(ms.minute_start, 1, 10)) AS day
        FROM minute_stats ms
        JOIN sessions s ON s.id = ms.session_id
        WHERE s.user_id = ?
        """,
        (user_id,),
    ).fetchone()
    if row is None or row["day"] is None:
        return None
    return date.fromisoformat(row["day"])


def _between() -> str:
    return "substr({column}, 1, 10) >= ? AND substr({column}, 1, 10) <= ?"


def summary(conn: sqlite3.Connection, user_id: int, start: date, end: date) -> dict:
    row = conn.execute(
        f"""
        SELECT
            COALESCE(SUM(ms.seconds_monitored), 0) AS monitored,
            COALESCE(SUM(ms.seconds_pose_valid), 0) AS pose_valid,
            COALESCE(SUM(ms.seconds_good_overall), 0) AS good_overall,
            COALESCE(SUM(ms.seconds_bad_head_lateral), 0) AS bad_head_lateral,
            COALESCE(SUM(ms.seconds_bad_forward_lean), 0) AS bad_forward_lean,
            COALESCE(SUM(ms.seconds_bad_shoulder_asymmetry), 0) AS bad_shoulder_asymmetry,
            COALESCE(SUM(ms.seconds_bad_shoulder_elevation), 0) AS bad_shoulder_elevation,
            COALESCE(SUM(ms.seconds_bad_proximity), 0) AS bad_proximity
        FROM minute_stats ms
        JOIN sessions s ON s.id = ms.session_id
        WHERE s.user_id = ?
          AND {_between().format(column='ms.minute_start')}
        """,
        (user_id, start.isoformat(), end.isoformat()),
    ).fetchone()
    alerts = conn.execute(
        f"""
        SELECT COUNT(*) AS n, AVG(a.duration_s) AS avg_duration
        FROM alerts a
        JOIN sessions s ON s.id = a.session_id
        WHERE s.user_id = ?
          AND {_between().format(column='a.started_at')}
        """,
        (user_id, start.isoformat(), end.isoformat()),
    ).fetchone()
    monitored = int(row["monitored"])
    pose_valid = int(row["pose_valid"])
    good = int(row["good_overall"])
    good_pct = 0.0 if pose_valid == 0 else 100.0 * good / pose_valid
    quality = 0.0 if monitored == 0 else 100.0 * pose_valid / monitored
    scored = [
        item
        for item in apply_streak(load_day_stats(conn, user_id))
        if start <= item.day <= end and item.monitored_minutes > 0
    ]
    score = weighted_score(scored)
    return {
        "seconds_monitored": monitored,
        "seconds_pose_valid": pose_valid,
        "seconds_good_overall": good,
        "seconds_bad_head_lateral": int(row["bad_head_lateral"]),
        "seconds_bad_forward_lean": int(row["bad_forward_lean"]),
        "seconds_bad_shoulder_asymmetry": int(row["bad_shoulder_asymmetry"]),
        "seconds_bad_shoulder_elevation": int(row["bad_shoulder_elevation"]),
        "seconds_bad_proximity": int(row["bad_proximity"]),
        "good_posture_pct": round(good_pct, 1),
        "pose_quality_pct": round(quality, 1),
        "alerts_count": int(alerts["n"]),
        "alerts_avg_duration_s": round(float(alerts["avg_duration"] or 0), 1),
        "score": None if score is None else round(score, 1),
        "has_data": monitored > 0,
    }


def hourly(conn: sqlite3.Connection, user_id: int, start: date, end: date) -> list[dict]:
    rows = conn.execute(
        f"""
        SELECT substr(ms.minute_start, 12, 2) AS hour,
               SUM(ms.seconds_good_overall) AS good_overall,
               SUM(ms.seconds_pose_valid) AS pose_valid
        FROM minute_stats ms
        JOIN sessions s ON s.id = ms.session_id
        WHERE s.user_id = ?
          AND {_between().format(column='ms.minute_start')}
        GROUP BY hour
        ORDER BY hour
        """,
        (user_id, start.isoformat(), end.isoformat()),
    ).fetchall()
    points = []
    for row in rows:
        pose_valid = int(row["pose_valid"] or 0)
        pct = 0.0 if pose_valid == 0 else 100.0 * int(row["good_overall"] or 0) / pose_valid
        points.append({"label": f"{row['hour']}h", "value": round(pct, 1)})
    return points


def weekly(conn: sqlite3.Connection, user_id: int, start: date, end: date) -> list[dict]:
    scored = [
        item
        for item in apply_streak(load_day_stats(conn, user_id))
        if start <= item.day <= end and item.monitored_minutes > 0
    ]
    buckets: dict[date, list] = {}
    for item in scored:
        week_start = item.day - timedelta(days=item.day.weekday())
        buckets.setdefault(week_start, []).append(item)
    points = []
    for week_start in sorted(buckets):
        chunk = buckets[week_start]
        pose = sum(item.monitored_minutes for item in chunk)
        if pose <= 0:
            continue
        pct = sum(item.good_pct * item.monitored_minutes for item in chunk) / pose
        points.append({"label": week_start.isoformat(), "value": round(pct, 1)})
    return points


def trend(conn: sqlite3.Connection, user_id: int, period: str, today: date) -> dict:
    scored = [item for item in apply_streak(load_day_stats(conn, user_id)) if item.monitored_minutes > 0]
    if period == "today":
        week_start = today - timedelta(days=6)
        week = [item for item in scored if week_start <= item.day <= today]
        today_item = next((item for item in scored if item.day == today), None)
        week_pct = None
        if week:
            minutes = sum(item.monitored_minutes for item in week)
            week_pct = round(
                sum(item.good_pct * item.monitored_minutes for item in week) / minutes,
                1,
            )
        return {
            "mode": "compare",
            "today_pct": None if today_item is None else round(today_item.good_pct, 1),
            "week_avg_pct": week_pct,
            "points": [],
        }
    if period == "week":
        start = today - timedelta(days=6)
        points = [
            {"label": item.day.strftime("%d/%m"), "value": round(item.good_pct, 1)}
            for item in scored
            if start <= item.day <= today
        ]
        return {"mode": "series", "points": points}
    start, end = period_bounds("months", today, earliest_day(conn, user_id))
    return {"mode": "series", "points": weekly(conn, user_id, start, end)}


def recent_alerts(conn: sqlite3.Connection, user_id: int, start: date, end: date, limit: int = 20) -> list[dict]:
    rows = conn.execute(
        f"""
        SELECT a.anomaly, a.started_at, a.duration_s
        FROM alerts a
        JOIN sessions s ON s.id = a.session_id
        WHERE s.user_id = ?
          AND {_between().format(column='a.started_at')}
        ORDER BY a.started_at DESC
        LIMIT ?
        """,
        (user_id, start.isoformat(), end.isoformat(), limit),
    ).fetchall()
    from ergovision.analysis.persistence import ANOMALY_LABELS

    return [
        {
            "anomaly": row["anomaly"],
            "label": ANOMALY_LABELS.get(row["anomaly"], row["anomaly"]),
            "started_at": row["started_at"],
            "duration_s": None if row["duration_s"] is None else round(float(row["duration_s"]), 1),
        }
        for row in rows
    ]


def gamification_view(conn: sqlite3.Connection, user_id: int, today: date) -> dict:
    scored = apply_streak(load_day_stats(conn, user_id))
    today_item = next((item for item in scored if item.day == today), None)
    badges = conn.execute(
        "SELECT badge_id, earned_at, date FROM badges_earned WHERE user_id = ? ORDER BY earned_at",
        (user_id,),
    ).fetchall()
    return {
        "score": None if today_item is None else today_item.score,
        "streak": current_streak(scored),
        "meta_atingida": False if today_item is None else today_item.meta,
        "good_posture_pct_today": None if today_item is None else round(today_item.good_pct, 1),
        "monitored_minutes_today": 0 if today_item is None else round(today_item.monitored_minutes, 1),
        "badges": [
            {
                "id": row["badge_id"],
                "label": BADGE_LABELS.get(row["badge_id"], row["badge_id"]),
                "earned_at": row["earned_at"],
                "date": row["date"],
            }
            for row in badges
        ],
    }
