from datetime import date

from fastapi.testclient import TestClient

from ergovision.dashboard_app.app import create_app
from ergovision.storage.db import Store, ensure_users


def _minute(day: date) -> dict:
    return {
        "minute_start": f"{day.isoformat()}T10:00",
        "seconds_monitored": 60,
        "seconds_pose_valid": 50,
        "seconds_good_overall": 40,
        "seconds_bad_head_lateral": 0,
        "seconds_bad_forward_lean": 0,
        "seconds_bad_shoulder_asymmetry": 0,
        "seconds_bad_shoulder_elevation": 0,
        "seconds_bad_proximity": 0,
        "avg_head_lateral_deg": 10,
        "avg_forward_lean_delta_deg": 2,
        "avg_shoulder_asymmetry_deg": 1,
        "avg_ear_shoulder_ratio": 0.7,
        "avg_proximity_ratio": 1,
        "alerts_started": 0,
    }


def test_create_rename_delete_user(tmp_path):
    db = tmp_path / "t.db"
    client = TestClient(create_app(db))
    created = client.post("/api/users", json={"display_name": "Ana"})
    assert created.status_code == 201
    body = created.json()
    assert body["display_name"] == "Ana"
    assert body["slug"] == "ana"
    assert body["kind"] == "real"

    renamed = client.patch(f"/api/users/{body['id']}", json={"display_name": "Ana Silva"})
    assert renamed.status_code == 200
    assert renamed.json()["display_name"] == "Ana Silva"
    assert renamed.json()["slug"] == "ana"

    store = Store(db)
    session = store.start_session(body["id"], "live", "2026-11-16T09:00:00")
    store.upsert_minute(session, _minute(date(2026, 11, 16)))
    davi_id = int(store.user_by_slug("davi")["id"])
    other = store.start_session(davi_id, "live", "2026-11-16T09:00:00")
    store.upsert_minute(other, _minute(date(2026, 11, 16)))
    store.close()

    deleted = client.delete(f"/api/users/{body['id']}")
    assert deleted.status_code == 204
    users = {user["slug"] for user in client.get("/api/users").json()}
    assert "ana" not in users
    assert "davi" in users
    summary = client.get(
        "/api/summary",
        params={"user_id": davi_id, "period": "today", "today": "2026-11-16"},
    )
    assert summary.status_code == 200
    assert summary.json()["seconds_monitored"] == 60


def test_ensure_users_only_when_empty(tmp_path):
    store = Store(tmp_path / "empty.db")
    assert {row["slug"] for row in store.list_users()} == {"mock", "davi"}
    store.delete_user(int(store.user_by_slug("mock")["id"]))
    ensure_users(store.conn)
    assert "mock" not in {row["slug"] for row in store.list_users()}
    store.close()


def test_empty_name_rejected(tmp_path):
    client = TestClient(create_app(tmp_path / "t.db"))
    response = client.post("/api/users", json={"display_name": "   "})
    assert response.status_code == 400


def test_monitor_start_conflict(tmp_path, monkeypatch):
    client = TestClient(create_app(tmp_path / "t.db"))
    users = client.get("/api/users").json()
    user_id = users[0]["id"]
    calls = {"n": 0}

    def fake_start(slug, notify=False, db_path=None):
        calls["n"] += 1
        if calls["n"] == 1:
            return 4242
        raise RuntimeError("monitor já está em execução")

    monkeypatch.setattr("ergovision.dashboard_app.app.start_monitor", fake_start)
    monkeypatch.setattr("ergovision.dashboard_app.app.monitor_running", lambda: calls["n"] > 0)
    first = client.post("/api/monitor/start", json={"user_id": user_id, "notify": True})
    assert first.status_code == 200
    assert first.json()["notify"] is True
    second = client.post("/api/monitor/start", json={"user_id": user_id, "notify": False})
    assert second.status_code == 409
