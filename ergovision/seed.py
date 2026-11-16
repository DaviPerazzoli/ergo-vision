"""Gera meses de histórico só para o usuário mock. Não mexe em sessões live."""

from datetime import date, datetime, timedelta

from ergovision.gamification.rules import recompute_user
from ergovision.storage.db import Store


def seed_mock_if_empty(store: Store, today: date | None = None) -> bool:
    today = today or date.today()
    user = store.user_by_slug("mock")
    if store.session_count(user["id"]) == 0:
        seed_mock(store, today)
        return True
    return ensure_mock_today(store, today)


def seed_mock(store: Store, today: date) -> None:
    user_id = int(store.user_by_slug("mock")["id"])
    start = today - timedelta(days=120)
    streak_days = _last_weekdays(today - timedelta(days=1), 5)
    day = start
    while day <= today:
        if day.weekday() < 5 or day == today:
            _insert_day(store, user_id, day, excellent=day in streak_days or day == today)
        day += timedelta(days=1)
    store.commit()
    recompute_user(store.conn, user_id, datetime.combine(today, datetime.min.time()))


def _last_weekdays(end: date, count: int) -> set[date]:
    found: list[date] = []
    cursor = end
    while len(found) < count:
        if cursor.weekday() < 5:
            found.append(cursor)
        cursor -= timedelta(days=1)
    return set(found)


def _insert_day(store: Store, user_id: int, day: date, excellent: bool) -> None:
    harsh = (not excellent) and day.weekday() == 0
    started = datetime(day.year, day.month, day.day, 9, 0, 0)
    session_id = store.start_session(user_id, "mock", started.isoformat(timespec="seconds"))
    rows = []
    alerts = []
    for hour in range(9, 15):
        worse = harsh or hour in (9, 14)
        if excellent:
            worse = False
        bad_lateral = 20 if worse else 3
        bad_lean = 18 if worse else 2
        bad_asym = 8 if worse else 2
        bad_elev = 10 if worse else 1
        bad_proximity = 0 if excellent else (12 if worse else 3)
        pose_valid = 54
        good = max(0, pose_valid - max(bad_lateral, bad_lean, bad_asym, bad_elev, bad_proximity))
        lateral = 28.0 if bad_lateral > 10 else 10.0
        lean_delta = 22.0 if bad_lean > 10 else 4.0
        tilt = 8.0 if bad_asym > 5 else 2.0
        elev = 0.55 if bad_elev > 5 else 0.72
        ratio = 1.4 if bad_proximity > 8 else 1.05
        for minute in range(0, 60, 5):
            stamp = datetime(day.year, day.month, day.day, hour, minute)
            rows.append(
                {
                    "minute_start": stamp.strftime("%Y-%m-%dT%H:%M"),
                    "seconds_monitored": 60 if minute == 0 else 0,
                    "seconds_pose_valid": pose_valid if minute == 0 else 0,
                    "seconds_good_overall": good if minute == 0 else 0,
                    "seconds_bad_head_lateral": bad_lateral if minute == 0 else 0,
                    "seconds_bad_forward_lean": bad_lean if minute == 0 else 0,
                    "seconds_bad_shoulder_asymmetry": bad_asym if minute == 0 else 0,
                    "seconds_bad_shoulder_elevation": bad_elev if minute == 0 else 0,
                    "seconds_bad_proximity": bad_proximity if minute == 0 else 0,
                    "avg_head_lateral_deg": lateral,
                    "avg_forward_lean_delta_deg": lean_delta,
                    "avg_shoulder_asymmetry_deg": tilt,
                    "avg_ear_shoulder_ratio": elev,
                    "avg_proximity_ratio": ratio,
                    "alerts_started": 1 if minute == 0 and worse else 0,
                }
            )
        if worse and not excellent:
            alert_at = datetime(day.year, day.month, day.day, hour, 10, 0)
            alerts.append(("forward_lean", alert_at, 45.0 if harsh else 18.0))
            alerts.append(("head_lateral", alert_at + timedelta(minutes=5), 20.0))
            if bad_proximity > 8:
                alerts.append(("proximity", alert_at + timedelta(minutes=20), 40.0))
            if bad_elev > 5:
                alerts.append(("shoulder_elevation", alert_at + timedelta(minutes=12), 25.0))
    expanded = []
    for row in rows:
        if row["seconds_monitored"] == 0:
            continue
        base = datetime.strptime(row["minute_start"], "%Y-%m-%dT%H:%M")
        for minute in range(60):
            stamp = base.replace(minute=minute)
            expanded.append(
                {
                    **row,
                    "minute_start": stamp.strftime("%Y-%m-%dT%H:%M"),
                    "alerts_started": 1 if minute == 10 else 0,
                }
            )
    store.insert_minutes(session_id, expanded)
    for anomaly, started, duration in alerts:
        store.insert_alert(
            session_id,
            anomaly,
            started.isoformat(timespec="seconds"),
            (started + timedelta(seconds=duration)).isoformat(timespec="seconds"),
            duration,
        )
    store.end_session(
        session_id,
        datetime(day.year, day.month, day.day, 15, 0, 0).isoformat(timespec="seconds"),
    )


def ensure_mock_today(store: Store, today: date) -> bool:
    """Preenche o dia corrente do Mock se o banco antigo só tinha dias passados."""
    user_id = int(store.user_by_slug("mock")["id"])
    row = store.conn.execute(
        """
        SELECT COUNT(*) AS n
        FROM minute_stats ms
        JOIN sessions s ON s.id = ms.session_id
        WHERE s.user_id = ? AND substr(ms.minute_start, 1, 10) = ?
        """,
        (user_id, today.isoformat()),
    ).fetchone()
    if int(row["n"]) > 0:
        return False
    _insert_day(store, user_id, today, excellent=True)
    store.commit()
    recompute_user(store.conn, user_id, datetime.combine(today, datetime.min.time()))
    return True


def main() -> None:
    store = Store()
    created = seed_mock_if_empty(store)
    print("seed do mock atualizado" if created else "mock já cobre o dia de hoje")
    store.close()


if __name__ == "__main__":
    main()
