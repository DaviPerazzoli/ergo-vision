from datetime import date, timedelta

from fastapi.testclient import TestClient

from ergovision.dashboard_app.app import create_app
from ergovision.gamification.rules import recompute_user
from ergovision.storage.db import Store


def _minute(day: date, good: int, bad_lateral: int = 0) -> dict:
    pose = good + bad_lateral
    return {
        "minute_start": f"{day.isoformat()}T10:00",
        "seconds_monitored": 60,
        "seconds_pose_valid": pose,
        "seconds_good_overall": good,
        "seconds_bad_head_lateral": bad_lateral,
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


def test_users_are_isolated(tmp_path):
    store = Store(tmp_path / "t.db")
    mock_id = int(store.user_by_slug("mock")["id"])
    davi_id = int(store.user_by_slug("davi")["id"])
    today = date(2026, 11, 15)
    mock_session = store.start_session(mock_id, "mock", f"{today.isoformat()}T09:00:00")
    davi_session = store.start_session(davi_id, "live", f"{today.isoformat()}T09:00:00")
    for offset in range(3):
        day = today - timedelta(days=offset)
        store.upsert_minute(mock_session, _minute(day, 40, 10))
        store.upsert_minute(davi_session, _minute(day, 10, 40))
    recompute_user(store.conn, mock_id)
    recompute_user(store.conn, davi_id)
    store.close()

    client = TestClient(create_app(tmp_path / "t.db"))
    users = client.get("/api/users").json()
    ids = {user["slug"]: user["id"] for user in users}
    mock = client.get("/api/summary", params={"user_id": ids["mock"], "period": "week", "today": today.isoformat()})
    davi = client.get("/api/summary", params={"user_id": ids["davi"], "period": "today", "today": today.isoformat()})
    assert mock.status_code == 200
    assert mock.json()["seconds_good_overall"] == 120
    assert davi.json()["seconds_good_overall"] == 10
    assert davi.json()["seconds_bad_head_lateral"] == 40
    anomalies = client.get("/api/anomalies", params={"user_id": ids["mock"], "period": "today", "today": today.isoformat()}).json()
    assert anomalies["head_lateral"] == 10
    assert "forward_lean" in anomalies
    assert "shoulder_elevation" in anomalies
    assert client.get("/api/health").json()["ok"] is True
    trend = client.get("/api/trend", params={"user_id": ids["mock"], "period": "today", "today": today.isoformat()})
    assert trend.status_code == 200
    assert trend.json()["mode"] == "compare"
    months = client.get("/api/distribution", params={"user_id": ids["mock"], "period": "months", "today": today.isoformat()})
    assert months.status_code == 200
