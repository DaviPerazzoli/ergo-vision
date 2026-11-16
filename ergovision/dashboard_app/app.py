import sqlite3
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from starlette.staticfiles import StaticFiles

from ergovision.dashboard_app.monitor_proc import monitor_running, start_monitor, stop_monitor
from ergovision.paths import DB_PATH, STATIC_DIR
from ergovision.storage.db import Store, connect, ensure_users, migrate
from ergovision.storage.queries import (
    earliest_day,
    gamification_view,
    hourly,
    period_bounds,
    recent_alerts,
    summary,
    trend,
    weekly,
)


class UserCreate(BaseModel):
    display_name: str = Field(min_length=1)


class UserRename(BaseModel):
    display_name: str = Field(min_length=1)


class MonitorStart(BaseModel):
    user_id: int
    notify: bool = False


def create_app(db_path: Path | None = None) -> FastAPI:
    path = Path(db_path) if db_path is not None else DB_PATH
    app = FastAPI(title="ErgoVision")
    app.state.db_path = path

    def connection() -> sqlite3.Connection:
        conn = connect(path)
        migrate(conn)
        ensure_users(conn)
        return conn

    def store() -> Store:
        return Store(path)

    def resolve_user(conn: sqlite3.Connection, user_id: int) -> sqlite3.Row:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="usuário não encontrado")
        return row

    def bounds(conn: sqlite3.Connection, user_id: int, period: str, today: date) -> tuple[date, date]:
        if period not in {"today", "week", "months"}:
            raise HTTPException(status_code=400, detail="período inválido")
        return period_bounds(period, today, earliest_day(conn, user_id))

    @app.get("/api/health")
    def health() -> dict:
        return {"ok": True, "monitor_running": monitor_running()}

    @app.get("/api/users")
    def users() -> list[dict]:
        conn = connection()
        try:
            rows = conn.execute(
                "SELECT id, slug, display_name, kind FROM users ORDER BY display_name"
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    @app.post("/api/users", status_code=201)
    def create_user(payload: UserCreate) -> dict:
        db = store()
        try:
            try:
                row = db.create_user(payload.display_name)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            return {
                "id": int(row["id"]),
                "slug": row["slug"],
                "display_name": row["display_name"],
                "kind": row["kind"],
            }
        finally:
            db.close()

    @app.patch("/api/users/{user_id}")
    def rename_user(user_id: int, payload: UserRename) -> dict:
        db = store()
        try:
            try:
                row = db.rename_user(user_id, payload.display_name)
            except KeyError as exc:
                raise HTTPException(status_code=404, detail="usuário não encontrado") from exc
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            return {
                "id": int(row["id"]),
                "slug": row["slug"],
                "display_name": row["display_name"],
                "kind": row["kind"],
            }
        finally:
            db.close()

    @app.delete("/api/users/{user_id}", status_code=204)
    def delete_user(user_id: int) -> None:
        db = store()
        try:
            try:
                db.delete_user(user_id)
            except KeyError as exc:
                raise HTTPException(status_code=404, detail="usuário não encontrado") from exc
        finally:
            db.close()

    @app.get("/api/monitor/status")
    def monitor_status() -> dict:
        return {"running": monitor_running()}

    @app.post("/api/monitor/start")
    def monitor_start(payload: MonitorStart) -> dict:
        db = store()
        try:
            try:
                user = db.user_by_id(payload.user_id)
            except KeyError as exc:
                raise HTTPException(status_code=404, detail="usuário não encontrado") from exc
            try:
                pid = start_monitor(user["slug"], notify=payload.notify, db_path=path)
            except RuntimeError as exc:
                raise HTTPException(status_code=409, detail=str(exc)) from exc
            return {
                "running": True,
                "pid": pid,
                "user_id": int(user["id"]),
                "slug": user["slug"],
                "notify": payload.notify,
            }
        finally:
            db.close()

    @app.post("/api/monitor/stop")
    def monitor_stop() -> dict:
        stopped = stop_monitor()
        return {"running": monitor_running(), "stopped": stopped}

    @app.get("/api/summary")
    def summary_route(
        user_id: int = Query(...),
        period: str = Query("today"),
        today: str | None = Query(None),
    ) -> dict:
        conn = connection()
        try:
            user = resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            start, end = bounds(conn, user_id, period, day)
            payload = summary(conn, user_id, start, end)
            payload.update(
                {
                    "user": dict(user),
                    "period": period,
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                }
            )
            return payload
        finally:
            conn.close()

    @app.get("/api/anomalies")
    def anomalies(
        user_id: int = Query(...),
        period: str = Query("today"),
        today: str | None = Query(None),
    ) -> dict:
        conn = connection()
        try:
            resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            start, end = bounds(conn, user_id, period, day)
            payload = summary(conn, user_id, start, end)
            return {
                "head_lateral": payload["seconds_bad_head_lateral"],
                "forward_lean": payload["seconds_bad_forward_lean"],
                "shoulder_asymmetry": payload["seconds_bad_shoulder_asymmetry"],
                "shoulder_elevation": payload["seconds_bad_shoulder_elevation"],
                "proximity": payload["seconds_bad_proximity"],
            }
        finally:
            conn.close()

    @app.get("/api/distribution")
    def distribution(
        user_id: int = Query(...),
        period: str = Query("today"),
        today: str | None = Query(None),
    ) -> dict:
        conn = connection()
        try:
            resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            start, end = bounds(conn, user_id, period, day)
            if period == "months":
                return {"kind": "week", "points": weekly(conn, user_id, start, end)}
            return {"kind": "hour", "points": hourly(conn, user_id, start, end)}
        finally:
            conn.close()

    @app.get("/api/trend")
    def trend_route(
        user_id: int = Query(...),
        period: str = Query("today"),
        today: str | None = Query(None),
    ) -> dict:
        conn = connection()
        try:
            resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            if period not in {"today", "week", "months"}:
                raise HTTPException(status_code=400, detail="período inválido")
            return trend(conn, user_id, period, day)
        finally:
            conn.close()

    @app.get("/api/alerts")
    def alerts(
        user_id: int = Query(...),
        period: str = Query("today"),
        today: str | None = Query(None),
        limit: int = Query(20, ge=1, le=20),
    ) -> list[dict]:
        conn = connection()
        try:
            resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            start, end = bounds(conn, user_id, period, day)
            return recent_alerts(conn, user_id, start, end, limit)
        finally:
            conn.close()

    @app.get("/api/gamification")
    def game(
        user_id: int = Query(...),
        today: str | None = Query(None),
    ) -> dict:
        conn = connection()
        try:
            resolve_user(conn, user_id)
            day = date.fromisoformat(today) if today else date.today()
            return gamification_view(conn, user_id, day)
        finally:
            conn.close()

    if STATIC_DIR.exists():
        app.mount("/", NoCacheStaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


class NoCacheStaticFiles(StaticFiles):
    """HTML/JS/CSS sempre frescos: o browser não guarda a página antiga dos botões."""

    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-store"
        return response
