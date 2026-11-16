import sqlite3
from datetime import datetime
from pathlib import Path

from ergovision.paths import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    display_name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('real', 'mock')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    started_at TEXT NOT NULL,
    ended_at TEXT,
    source TEXT NOT NULL CHECK (source IN ('live', 'mock'))
);

CREATE TABLE IF NOT EXISTS minute_stats (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    minute_start TEXT NOT NULL,
    seconds_monitored INTEGER NOT NULL,
    seconds_pose_valid INTEGER NOT NULL,
    seconds_good_overall INTEGER NOT NULL,
    seconds_bad_neck INTEGER NOT NULL,
    seconds_bad_shoulders INTEGER NOT NULL,
    seconds_bad_proximity INTEGER NOT NULL,
    avg_neck_angle REAL,
    avg_shoulder_delta REAL,
    avg_proximity_ratio REAL,
    alerts_started INTEGER NOT NULL DEFAULT 0,
    UNIQUE (session_id, minute_start)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    anomaly TEXT NOT NULL CHECK (anomaly IN ('neck', 'shoulders', 'proximity')),
    started_at TEXT NOT NULL,
    ended_at TEXT,
    duration_s REAL
);

CREATE TABLE IF NOT EXISTS calibration (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    proximity_reference REAL NOT NULL,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS daily_scores (
    user_id INTEGER NOT NULL REFERENCES users(id),
    date TEXT NOT NULL,
    score_0_100 INTEGER NOT NULL,
    good_posture_pct REAL NOT NULL,
    alerts_total INTEGER NOT NULL,
    monitored_minutes REAL NOT NULL,
    streak_after INTEGER NOT NULL,
    meta_atingida INTEGER NOT NULL,
    PRIMARY KEY (user_id, date)
);

CREATE TABLE IF NOT EXISTS badges_earned (
    user_id INTEGER NOT NULL REFERENCES users(id),
    badge_id TEXT NOT NULL,
    earned_at TEXT NOT NULL,
    date TEXT NOT NULL,
    PRIMARY KEY (user_id, badge_id)
);

CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_minutes_session ON minute_stats(session_id, minute_start);
CREATE INDEX IF NOT EXISTS idx_alerts_session ON alerts(session_id);
"""

DEMO_USERS = (
    ("mock", "Mock", "mock"),
    ("davi", "Davi", "real"),
)


def iso_now(moment: datetime | None = None) -> str:
    moment = moment or datetime.now()
    return moment.replace(microsecond=0).isoformat(timespec="seconds")


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def migrate(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def ensure_users(conn: sqlite3.Connection) -> None:
    created = iso_now()
    for slug, name, kind in DEMO_USERS:
        conn.execute(
            """
            INSERT INTO users (slug, display_name, kind, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(slug) DO NOTHING
            """,
            (slug, name, kind, created),
        )
    conn.commit()


class Store:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path is not None else DB_PATH
        self.conn = connect(self.path)
        migrate(self.conn)
        ensure_users(self.conn)

    def close(self) -> None:
        self.conn.close()

    def user_by_slug(self, slug: str) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM users WHERE slug = ?", (slug,)).fetchone()
        if row is None:
            raise KeyError(slug)
        return row

    def list_users(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM users ORDER BY display_name"))

    def session_count(self, user_id: int) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS n FROM sessions WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return int(row["n"])

    def start_session(self, user_id: int, source: str, started_at: str | None = None) -> int:
        cur = self.conn.execute(
            "INSERT INTO sessions (user_id, started_at, source) VALUES (?, ?, ?)",
            (user_id, started_at or iso_now(), source),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def end_session(self, session_id: int, ended_at: str | None = None) -> None:
        self.conn.execute(
            "UPDATE sessions SET ended_at = ? WHERE id = ?",
            (ended_at or iso_now(), session_id),
        )
        self.conn.commit()

    def upsert_minute(self, session_id: int, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO minute_stats (
                session_id, minute_start, seconds_monitored, seconds_pose_valid,
                seconds_good_overall, seconds_bad_neck, seconds_bad_shoulders,
                seconds_bad_proximity, avg_neck_angle, avg_shoulder_delta,
                avg_proximity_ratio, alerts_started
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id, minute_start) DO UPDATE SET
                seconds_monitored = excluded.seconds_monitored,
                seconds_pose_valid = excluded.seconds_pose_valid,
                seconds_good_overall = excluded.seconds_good_overall,
                seconds_bad_neck = excluded.seconds_bad_neck,
                seconds_bad_shoulders = excluded.seconds_bad_shoulders,
                seconds_bad_proximity = excluded.seconds_bad_proximity,
                avg_neck_angle = excluded.avg_neck_angle,
                avg_shoulder_delta = excluded.avg_shoulder_delta,
                avg_proximity_ratio = excluded.avg_proximity_ratio,
                alerts_started = excluded.alerts_started
            """,
            (
                session_id,
                row["minute_start"],
                row["seconds_monitored"],
                row["seconds_pose_valid"],
                row["seconds_good_overall"],
                row["seconds_bad_neck"],
                row["seconds_bad_shoulders"],
                row["seconds_bad_proximity"],
                row["avg_neck_angle"],
                row["avg_shoulder_delta"],
                row["avg_proximity_ratio"],
                row["alerts_started"],
            ),
        )
        self.conn.commit()

    def insert_minutes(self, session_id: int, rows: list[dict]) -> None:
        payload = [
            (
                session_id,
                row["minute_start"],
                row["seconds_monitored"],
                row["seconds_pose_valid"],
                row["seconds_good_overall"],
                row["seconds_bad_neck"],
                row["seconds_bad_shoulders"],
                row["seconds_bad_proximity"],
                row["avg_neck_angle"],
                row["avg_shoulder_delta"],
                row["avg_proximity_ratio"],
                row["alerts_started"],
            )
            for row in rows
        ]
        self.conn.executemany(
            """
            INSERT INTO minute_stats (
                session_id, minute_start, seconds_monitored, seconds_pose_valid,
                seconds_good_overall, seconds_bad_neck, seconds_bad_shoulders,
                seconds_bad_proximity, avg_neck_angle, avg_shoulder_delta,
                avg_proximity_ratio, alerts_started
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            payload,
        )

    def insert_alert(
        self,
        session_id: int,
        anomaly: str,
        started_at: str,
        ended_at: str | None = None,
        duration_s: float | None = None,
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO alerts (session_id, anomaly, started_at, ended_at, duration_s)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, anomaly, started_at, ended_at, duration_s),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def close_alert(self, alert_id: int, ended_at: str, duration_s: float) -> None:
        self.conn.execute(
            "UPDATE alerts SET ended_at = ?, duration_s = ? WHERE id = ?",
            (ended_at, duration_s, alert_id),
        )
        self.conn.commit()

    def set_calibration(self, user_id: int, proximity_reference: float, created_at: str | None = None) -> None:
        self.conn.execute(
            "UPDATE calibration SET is_active = 0 WHERE user_id = ? AND is_active = 1",
            (user_id,),
        )
        self.conn.execute(
            """
            INSERT INTO calibration (user_id, created_at, proximity_reference, is_active)
            VALUES (?, ?, ?, 1)
            """,
            (user_id, created_at or iso_now(), proximity_reference),
        )
        self.conn.commit()

    def active_calibration(self, user_id: int) -> float | None:
        row = self.conn.execute(
            """
            SELECT proximity_reference FROM calibration
            WHERE user_id = ? AND is_active = 1
            ORDER BY id DESC LIMIT 1
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        return float(row["proximity_reference"])

    def commit(self) -> None:
        self.conn.commit()
