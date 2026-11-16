import re
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path

from ergovision.analysis.metrics import CalibrationRef
from ergovision.paths import DB_PATH

SCHEMA_VERSION = 4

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
    seconds_bad_head_lateral INTEGER NOT NULL,
    seconds_bad_forward_lean INTEGER NOT NULL,
    seconds_bad_shoulder_asymmetry INTEGER NOT NULL,
    seconds_bad_shoulder_elevation INTEGER NOT NULL,
    seconds_bad_proximity INTEGER NOT NULL,
    avg_head_lateral_deg REAL,
    avg_forward_lean_delta_deg REAL,
    avg_shoulder_asymmetry_deg REAL,
    avg_ear_shoulder_ratio REAL,
    avg_proximity_ratio REAL,
    alerts_started INTEGER NOT NULL DEFAULT 0,
    UNIQUE (session_id, minute_start)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    anomaly TEXT NOT NULL CHECK (anomaly IN (
        'head_lateral', 'forward_lean', 'shoulder_asymmetry',
        'shoulder_elevation', 'proximity'
    )),
    started_at TEXT NOT NULL,
    ended_at TEXT,
    duration_s REAL
);

CREATE TABLE IF NOT EXISTS calibration (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    proximity_reference REAL NOT NULL,
    forward_lean_zero_deg REAL,
    forward_axis_x REAL,
    forward_axis_z REAL,
    ear_shoulder_ratio REAL,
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


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def _upgrade_from_v1(conn: sqlite3.Connection) -> None:
    """Reescreve minute_stats, alerts e calibration do schema v1 para v1.1."""
    cols = _columns(conn, "minute_stats")
    if "seconds_bad_neck" in cols and "seconds_bad_head_lateral" not in cols:
        conn.execute(
            """
            CREATE TABLE minute_stats_v11 (
                id INTEGER PRIMARY KEY,
                session_id INTEGER NOT NULL REFERENCES sessions(id),
                minute_start TEXT NOT NULL,
                seconds_monitored INTEGER NOT NULL,
                seconds_pose_valid INTEGER NOT NULL,
                seconds_good_overall INTEGER NOT NULL,
                seconds_bad_head_lateral INTEGER NOT NULL,
                seconds_bad_forward_lean INTEGER NOT NULL,
                seconds_bad_shoulder_asymmetry INTEGER NOT NULL,
                seconds_bad_shoulder_elevation INTEGER NOT NULL,
                seconds_bad_proximity INTEGER NOT NULL,
                avg_head_lateral_deg REAL,
                avg_forward_lean_delta_deg REAL,
                avg_shoulder_asymmetry_deg REAL,
                avg_ear_shoulder_ratio REAL,
                avg_proximity_ratio REAL,
                alerts_started INTEGER NOT NULL DEFAULT 0,
                UNIQUE (session_id, minute_start)
            )
            """
        )
        conn.execute(
            """
            INSERT INTO minute_stats_v11 (
                id, session_id, minute_start, seconds_monitored, seconds_pose_valid,
                seconds_good_overall, seconds_bad_head_lateral, seconds_bad_forward_lean,
                seconds_bad_shoulder_asymmetry, seconds_bad_shoulder_elevation,
                seconds_bad_proximity, avg_head_lateral_deg, avg_forward_lean_delta_deg,
                avg_shoulder_asymmetry_deg, avg_ear_shoulder_ratio, avg_proximity_ratio,
                alerts_started
            )
            SELECT
                id, session_id, minute_start, seconds_monitored, seconds_pose_valid,
                seconds_good_overall, seconds_bad_neck, 0,
                seconds_bad_shoulders, 0,
                seconds_bad_proximity, avg_neck_angle, NULL,
                avg_shoulder_delta, NULL, avg_proximity_ratio,
                alerts_started
            FROM minute_stats
            """
        )
        conn.execute("DROP TABLE minute_stats")
        conn.execute("ALTER TABLE minute_stats_v11 RENAME TO minute_stats")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_minutes_session ON minute_stats(session_id, minute_start)"
        )

    alert_sql = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='alerts'"
    ).fetchone()
    if alert_sql and "head_lateral" not in (alert_sql["sql"] or ""):
        conn.execute(
            """
            CREATE TABLE alerts_v11 (
                id INTEGER PRIMARY KEY,
                session_id INTEGER NOT NULL REFERENCES sessions(id),
                anomaly TEXT NOT NULL CHECK (anomaly IN (
                    'head_lateral', 'forward_lean', 'shoulder_asymmetry',
                    'shoulder_elevation', 'proximity'
                )),
                started_at TEXT NOT NULL,
                ended_at TEXT,
                duration_s REAL
            )
            """
        )
        conn.execute(
            """
            INSERT INTO alerts_v11 (id, session_id, anomaly, started_at, ended_at, duration_s)
            SELECT
                id, session_id,
                CASE anomaly
                    WHEN 'neck' THEN 'head_lateral'
                    WHEN 'shoulders' THEN 'shoulder_asymmetry'
                    ELSE anomaly
                END,
                started_at, ended_at, duration_s
            FROM alerts
            """
        )
        conn.execute("DROP TABLE alerts")
        conn.execute("ALTER TABLE alerts_v11 RENAME TO alerts")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_alerts_session ON alerts(session_id)")

    calib_cols = _columns(conn, "calibration")
    if "forward_lean_zero_deg" not in calib_cols:
        conn.execute("ALTER TABLE calibration ADD COLUMN forward_lean_zero_deg REAL")
        conn.execute("ALTER TABLE calibration ADD COLUMN forward_axis_x REAL")
        conn.execute("ALTER TABLE calibration ADD COLUMN forward_axis_z REAL")
        conn.execute("ALTER TABLE calibration ADD COLUMN ear_shoulder_ratio REAL")


def _invalidate_pixel_elevation_calibration(conn: sqlite3.Connection) -> None:
    """v1.1 media elevação em world 3D; a partir da v3 a razão é em pixels.

    Zera zero da inclinação e razão orelha–ombro para forçar nova tecla `c`.
    A proximidade (já em pixels) permanece.
    """
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "calibration" not in tables:
        return
    cols = _columns(conn, "calibration")
    if "ear_shoulder_ratio" not in cols:
        return
    conn.execute(
        """
        UPDATE calibration
        SET ear_shoulder_ratio = NULL,
            forward_lean_zero_deg = NULL,
            forward_axis_x = NULL,
            forward_axis_z = NULL
        WHERE is_active = 1
        """
    )


def _invalidate_nose_elevation_ratio(conn: sqlite3.Connection) -> None:
    """v4: elevação passa de orelha–ombro para nariz–ombro. Só zera essa razão.

    Inclinação à frente e proximidade já calibradas permanecem.
    """
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "calibration" not in tables:
        return
    cols = _columns(conn, "calibration")
    if "ear_shoulder_ratio" not in cols:
        return
    conn.execute(
        "UPDATE calibration SET ear_shoulder_ratio = NULL WHERE is_active = 1"
    )


def migrate(conn: sqlite3.Connection) -> None:
    version = int(conn.execute("PRAGMA user_version").fetchone()[0])
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    legacy = "minute_stats" in tables and "seconds_bad_neck" in _columns(conn, "minute_stats")

    if version < 2 and legacy:
        _upgrade_from_v1(conn)

    conn.executescript(SCHEMA)
    if version < 2:
        # Bancos já migrados ou criados frescos.
        if "minute_stats" in tables and "seconds_bad_head_lateral" not in _columns(conn, "minute_stats"):
            # CREATE IF NOT EXISTS não recria; força upgrade se ainda legado.
            if "seconds_bad_neck" in _columns(conn, "minute_stats"):
                _upgrade_from_v1(conn)
    if version < 3:
        _invalidate_pixel_elevation_calibration(conn)
    if version < 4:
        _invalidate_nose_elevation_ratio(conn)
    if version < SCHEMA_VERSION:
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    conn.commit()


def ensure_users(conn: sqlite3.Connection) -> None:
    """Insere Mock e Davi só quando a tabela de usuários está vazia."""
    count = int(conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"])
    if count > 0:
        return
    created = iso_now()
    for slug, name, kind in DEMO_USERS:
        conn.execute(
            """
            INSERT INTO users (slug, display_name, kind, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (slug, name, kind, created),
        )
    conn.commit()


def slugify_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name)
    ascii_name = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")
    return slug or "usuario"


def unique_slug(conn: sqlite3.Connection, base: str) -> str:
    candidate = base
    index = 2
    while conn.execute("SELECT 1 FROM users WHERE slug = ?", (candidate,)).fetchone():
        candidate = f"{base}-{index}"
        index += 1
    return candidate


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

    def user_by_id(self, user_id: int) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise KeyError(user_id)
        return row

    def create_user(self, display_name: str, kind: str = "real") -> sqlite3.Row:
        name = display_name.strip()
        if not name:
            raise ValueError("nome vazio")
        if kind not in {"real", "mock"}:
            raise ValueError("kind inválido")
        base = slugify_name(name)
        slug = unique_slug(self.conn, base)
        cur = self.conn.execute(
            """
            INSERT INTO users (slug, display_name, kind, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (slug, name, kind, iso_now()),
        )
        self.conn.commit()
        return self.user_by_id(int(cur.lastrowid))

    def rename_user(self, user_id: int, display_name: str) -> sqlite3.Row:
        name = display_name.strip()
        if not name:
            raise ValueError("nome vazio")
        self.user_by_id(user_id)
        self.conn.execute(
            "UPDATE users SET display_name = ? WHERE id = ?",
            (name, user_id),
        )
        self.conn.commit()
        return self.user_by_id(user_id)

    def delete_user(self, user_id: int) -> None:
        self.user_by_id(user_id)
        session_ids = [
            int(row["id"])
            for row in self.conn.execute(
                "SELECT id FROM sessions WHERE user_id = ?",
                (user_id,),
            )
        ]
        if session_ids:
            placeholders = ",".join("?" * len(session_ids))
            self.conn.execute(
                f"DELETE FROM minute_stats WHERE session_id IN ({placeholders})",
                session_ids,
            )
            self.conn.execute(
                f"DELETE FROM alerts WHERE session_id IN ({placeholders})",
                session_ids,
            )
            self.conn.execute(
                f"DELETE FROM sessions WHERE id IN ({placeholders})",
                session_ids,
            )
        self.conn.execute("DELETE FROM calibration WHERE user_id = ?", (user_id,))
        self.conn.execute("DELETE FROM daily_scores WHERE user_id = ?", (user_id,))
        self.conn.execute("DELETE FROM badges_earned WHERE user_id = ?", (user_id,))
        self.conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()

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
                seconds_good_overall, seconds_bad_head_lateral, seconds_bad_forward_lean,
                seconds_bad_shoulder_asymmetry, seconds_bad_shoulder_elevation,
                seconds_bad_proximity, avg_head_lateral_deg, avg_forward_lean_delta_deg,
                avg_shoulder_asymmetry_deg, avg_ear_shoulder_ratio, avg_proximity_ratio,
                alerts_started
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(session_id, minute_start) DO UPDATE SET
                seconds_monitored = excluded.seconds_monitored,
                seconds_pose_valid = excluded.seconds_pose_valid,
                seconds_good_overall = excluded.seconds_good_overall,
                seconds_bad_head_lateral = excluded.seconds_bad_head_lateral,
                seconds_bad_forward_lean = excluded.seconds_bad_forward_lean,
                seconds_bad_shoulder_asymmetry = excluded.seconds_bad_shoulder_asymmetry,
                seconds_bad_shoulder_elevation = excluded.seconds_bad_shoulder_elevation,
                seconds_bad_proximity = excluded.seconds_bad_proximity,
                avg_head_lateral_deg = excluded.avg_head_lateral_deg,
                avg_forward_lean_delta_deg = excluded.avg_forward_lean_delta_deg,
                avg_shoulder_asymmetry_deg = excluded.avg_shoulder_asymmetry_deg,
                avg_ear_shoulder_ratio = excluded.avg_ear_shoulder_ratio,
                avg_proximity_ratio = excluded.avg_proximity_ratio,
                alerts_started = excluded.alerts_started
            """,
            (
                session_id,
                row["minute_start"],
                row["seconds_monitored"],
                row["seconds_pose_valid"],
                row["seconds_good_overall"],
                row["seconds_bad_head_lateral"],
                row["seconds_bad_forward_lean"],
                row["seconds_bad_shoulder_asymmetry"],
                row["seconds_bad_shoulder_elevation"],
                row["seconds_bad_proximity"],
                row["avg_head_lateral_deg"],
                row["avg_forward_lean_delta_deg"],
                row["avg_shoulder_asymmetry_deg"],
                row["avg_ear_shoulder_ratio"],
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
                row["seconds_bad_head_lateral"],
                row["seconds_bad_forward_lean"],
                row["seconds_bad_shoulder_asymmetry"],
                row["seconds_bad_shoulder_elevation"],
                row["seconds_bad_proximity"],
                row["avg_head_lateral_deg"],
                row["avg_forward_lean_delta_deg"],
                row["avg_shoulder_asymmetry_deg"],
                row["avg_ear_shoulder_ratio"],
                row["avg_proximity_ratio"],
                row["alerts_started"],
            )
            for row in rows
        ]
        self.conn.executemany(
            """
            INSERT INTO minute_stats (
                session_id, minute_start, seconds_monitored, seconds_pose_valid,
                seconds_good_overall, seconds_bad_head_lateral, seconds_bad_forward_lean,
                seconds_bad_shoulder_asymmetry, seconds_bad_shoulder_elevation,
                seconds_bad_proximity, avg_head_lateral_deg, avg_forward_lean_delta_deg,
                avg_shoulder_asymmetry_deg, avg_ear_shoulder_ratio, avg_proximity_ratio,
                alerts_started
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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

    def set_calibration(
        self,
        user_id: int,
        calibration: CalibrationRef,
        created_at: str | None = None,
    ) -> None:
        self.conn.execute(
            "UPDATE calibration SET is_active = 0 WHERE user_id = ? AND is_active = 1",
            (user_id,),
        )
        self.conn.execute(
            """
            INSERT INTO calibration (
                user_id, created_at, proximity_reference,
                forward_lean_zero_deg, forward_axis_x, forward_axis_z,
                ear_shoulder_ratio, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                user_id,
                created_at or iso_now(),
                calibration.proximity_reference,
                calibration.forward_lean_zero_deg,
                calibration.forward_axis_x,
                calibration.forward_axis_z,
                calibration.ear_shoulder_ratio,
            ),
        )
        self.conn.commit()

    def active_calibration(self, user_id: int) -> CalibrationRef | None:
        row = self.conn.execute(
            """
            SELECT proximity_reference, forward_lean_zero_deg, forward_axis_x,
                   forward_axis_z, ear_shoulder_ratio
            FROM calibration
            WHERE user_id = ? AND is_active = 1
            ORDER BY id DESC LIMIT 1
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        return CalibrationRef(
            proximity_reference=float(row["proximity_reference"]),
            forward_lean_zero_deg=(
                None if row["forward_lean_zero_deg"] is None else float(row["forward_lean_zero_deg"])
            ),
            forward_axis_x=None if row["forward_axis_x"] is None else float(row["forward_axis_x"]),
            forward_axis_z=None if row["forward_axis_z"] is None else float(row["forward_axis_z"]),
            ear_shoulder_ratio=(
                None if row["ear_shoulder_ratio"] is None else float(row["ear_shoulder_ratio"])
            ),
        )

    def commit(self) -> None:
        self.conn.commit()
