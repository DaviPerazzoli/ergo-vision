from datetime import date, timedelta

from fastapi.testclient import TestClient

from ergovision.dashboard_app.app import create_app
from ergovision.gamification.rules import recompute_user
from ergovision.storage.db import Store


def _minute(day: date, good: int, bad_neck: int = 0) -> dict:
    pose = good + bad_neck
    return {
        "minute_start": f"{day.isoformat()}T10:00",
        "seconds_monitored": 60,
        "seconds_pose_valid": pose,
        "seconds_good_overall": good,
        "seconds_bad_neck": bad_neck,
        "seconds_bad_shoulders": 0,
        "seconds_bad_proximity": 0,
        "avg_neck_angle": 10,
        "avg_shoulder_delta": 1,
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
    assert davi.json()["seconds_bad_neck"] == 40
    anomalies = client.get("/api/anomalies", params={"user_id": ids["mock"], "period": "today", "today": today.isoformat()}).json()
    assert anomalies["neck"] == 10
    assert client.get("/api/health").json()["ok"] is True
    trend = client.get("/api/trend", params={"user_id": ids["mock"], "period": "today", "today": today.isoformat()})
    assert trend.status_code == 200
    assert trend.json()["mode"] == "compare"
    months = client.get("/api/distribution", params={"user_id": ids["mock"], "period": "months", "today": today.isoformat()})
    assert months.status_code == 200
