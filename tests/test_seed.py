from datetime import date

from ergovision.seed import seed_mock_if_empty
from ergovision.storage.db import Store
from ergovision.storage.queries import summary


def test_seed_fills_only_mock_and_is_idempotent(tmp_path):
    store = Store(tmp_path / "t.db")
    assert seed_mock_if_empty(store, date(2026, 11, 15)) is True
    assert seed_mock_if_empty(store, date(2026, 11, 15)) is False
    mock_id = int(store.user_by_slug("mock")["id"])
    davi_id = int(store.user_by_slug("davi")["id"])
    assert store.session_count(mock_id) > 20
    assert store.session_count(davi_id) == 0
    payload = summary(store.conn, mock_id, date(2026, 7, 1), date(2026, 11, 14))
    assert payload["has_data"] is True
    today_payload = summary(store.conn, mock_id, date(2026, 11, 15), date(2026, 11, 15))
    assert today_payload["has_data"] is True
    badges = {
        row["badge_id"]
        for row in store.conn.execute("SELECT badge_id FROM badges_earned WHERE user_id = ?", (mock_id,))
    }
    assert "streak_5" in badges
    assert "first_session" in badges
    store.close()
