import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, timedelta

BADGE_LABELS = {
    "first_session": "Primeira sessão",
    "no_proximity_day": "Dia sem alerta de proximidade",
    "streak_5": "Sequência de 5 dias",
}

META_GOOD_PCT = 70.0
META_MINUTES = 30.0
LONG_ALERT_S = 30.0
PENALTY_PER_LONG_ALERT = 2
PENALTY_CAP = 30
FIRST_SESSION_MINUTES = 15.0
STREAK_BADGE = 5


def compute_score(good_posture_pct: float, long_alerts: int) -> int:
    base = int(round(good_pct_clamped(good_posture_pct)))
    penalty = min(PENALTY_CAP, PENALTY_PER_LONG_ALERT * max(0, long_alerts))
    return max(0, min(100, base - penalty))


def good_pct_clamped(value: float) -> float:
    return max(0.0, min(100.0, value))


def meta_atingida(good_posture_pct: float, monitored_minutes: float) -> bool:
    return good_posture_pct >= META_GOOD_PCT and monitored_minutes >= META_MINUTES


@dataclass
class DayStats:
    day: date
    seconds_monitored: int = 0
    seconds_pose_valid: int = 0
    seconds_good_overall: int = 0
    alerts_total: int = 0
    long_alerts: int = 0
    proximity_alerts: int = 0

    @property
    def monitored_minutes(self) -> float:
        return self.seconds_monitored / 60.0

    @property
    def good_pct(self) -> float:
        if self.seconds_pose_valid <= 0:
            return 0.0
        return 100.0 * self.seconds_good_overall / self.seconds_pose_valid

    @property
    def score(self) -> int:
        return compute_score(self.good_pct, self.long_alerts)

    @property
    def meta(self) -> bool:
        return meta_atingida(self.good_pct, self.monitored_minutes)

    @property
    def counts_for_streak(self) -> bool:
        return self.monitored_minutes >= META_MINUTES


@dataclass
class DayScore:
    day: date
    score: int
    good_pct: float
    alerts_total: int
    monitored_minutes: float
    streak_after: int
    meta: bool
    long_alerts: int = 0
    proximity_alerts: int = 0


def apply_streak(days: list[DayStats]) -> list[DayScore]:
    """Percorre o calendário entre o primeiro e o último dia com dados.

    Dia sem monitoramento suficiente não aumenta e não zera a sequência.
    """
    if not days:
        return []
    by_day = {item.day: item for item in days}
    cursor = min(by_day)
    last = max(by_day)
    streak = 0
    scored: list[DayScore] = []
    while cursor <= last:
        stats = by_day.get(cursor)
        if stats is None or not stats.counts_for_streak:
            if stats is not None and stats.seconds_monitored > 0:
                scored.append(_to_score(stats, streak, False))
            cursor += timedelta(days=1)
            continue
        if stats.meta:
            streak += 1
        else:
            streak = 0
        scored.append(_to_score(stats, streak, stats.meta))
        cursor += timedelta(days=1)
    return scored


def _to_score(stats: DayStats, streak_after: int, meta: bool) -> DayScore:
    return DayScore(
        day=stats.day,
        score=stats.score,
        good_pct=stats.good_pct,
        alerts_total=stats.alerts_total,
        monitored_minutes=stats.monitored_minutes,
        streak_after=streak_after,
        meta=meta,
        long_alerts=stats.long_alerts,
        proximity_alerts=stats.proximity_alerts,
    )


def current_streak(scored: list[DayScore]) -> int:
    if not scored:
        return 0
    return scored[-1].streak_after


def weighted_score(scored: list[DayScore]) -> float | None:
    total_minutes = sum(item.monitored_minutes for item in scored)
    if total_minutes <= 0:
        return None
    return sum(item.score * item.monitored_minutes for item in scored) / total_minutes


def load_day_stats(conn: sqlite3.Connection, user_id: int) -> list[DayStats]:
    rows = conn.execute(
        """
        SELECT substr(ms.minute_start, 1, 10) AS day,
               SUM(ms.seconds_monitored) AS monitored,
               SUM(ms.seconds_pose_valid) AS pose_valid,
               SUM(ms.seconds_good_overall) AS good_overall
        FROM minute_stats ms
        JOIN sessions s ON s.id = ms.session_id
        WHERE s.user_id = ?
        GROUP BY day
        ORDER BY day
        """,
        (user_id,),
    ).fetchall()
    alerts = conn.execute(
        """
        SELECT substr(a.started_at, 1, 10) AS day,
               COUNT(*) AS total,
               SUM(CASE WHEN a.duration_s > ? THEN 1 ELSE 0 END) AS long_alerts,
               SUM(CASE WHEN a.anomaly = 'proximity' THEN 1 ELSE 0 END) AS proximity_alerts
        FROM alerts a
        JOIN sessions s ON s.id = a.session_id
        WHERE s.user_id = ?
        GROUP BY day
        """,
        (LONG_ALERT_S, user_id),
    ).fetchall()
    alert_by_day = {row["day"]: row for row in alerts}
    stats = []
    for row in rows:
        extra = alert_by_day.get(row["day"])
        stats.append(
            DayStats(
                day=date.fromisoformat(row["day"]),
                seconds_monitored=int(row["monitored"] or 0),
                seconds_pose_valid=int(row["pose_valid"] or 0),
                seconds_good_overall=int(row["good_overall"] or 0),
                alerts_total=int(extra["total"]) if extra else 0,
                long_alerts=int(extra["long_alerts"] or 0) if extra else 0,
                proximity_alerts=int(extra["proximity_alerts"] or 0) if extra else 0,
            )
        )
    return stats


def recompute_user(conn: sqlite3.Connection, user_id: int, now: datetime | None = None) -> list[DayScore]:
    scored = apply_streak(load_day_stats(conn, user_id))
    for item in scored:
        conn.execute(
            """
            INSERT INTO daily_scores (
                user_id, date, score_0_100, good_posture_pct, alerts_total,
                monitored_minutes, streak_after, meta_atingida
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, date) DO UPDATE SET
                score_0_100 = excluded.score_0_100,
                good_posture_pct = excluded.good_posture_pct,
                alerts_total = excluded.alerts_total,
                monitored_minutes = excluded.monitored_minutes,
                streak_after = excluded.streak_after,
                meta_atingida = excluded.meta_atingida
            """,
            (
                user_id,
                item.day.isoformat(),
                item.score,
                item.good_pct,
                item.alerts_total,
                item.monitored_minutes,
                item.streak_after,
                1 if item.meta else 0,
            ),
        )
    _award_badges(conn, user_id, scored, now or datetime.now())
    conn.commit()
    return scored


def _award_badges(
    conn: sqlite3.Connection,
    user_id: int,
    scored: list[DayScore],
    now: datetime,
) -> None:
    first = conn.execute(
        """
        SELECT s.started_at AS started_at,
               SUM(ms.seconds_monitored) AS monitored
        FROM sessions s
        JOIN minute_stats ms ON ms.session_id = s.id
        WHERE s.user_id = ?
        GROUP BY s.id
        HAVING monitored >= ?
        ORDER BY s.started_at
        LIMIT 1
        """,
        (user_id, int(FIRST_SESSION_MINUTES * 60)),
    ).fetchone()
    if first is not None:
        _insert_badge(conn, user_id, "first_session", first["started_at"][:10], now)

    for item in scored:
        if item.meta and item.proximity_alerts == 0:
            _insert_badge(conn, user_id, "no_proximity_day", item.day.isoformat(), now)
            break
    for item in scored:
        if item.streak_after >= STREAK_BADGE:
            _insert_badge(conn, user_id, "streak_5", item.day.isoformat(), now)
            break


def _insert_badge(conn: sqlite3.Connection, user_id: int, badge_id: str, day: str, now: datetime) -> None:
    conn.execute(
        """
        INSERT INTO badges_earned (user_id, badge_id, earned_at, date)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, badge_id) DO NOTHING
        """,
        (user_id, badge_id, now.replace(microsecond=0).isoformat(timespec="seconds"), day),
    )
