from datetime import datetime
from unittest.mock import MagicMock

from ergovision.analysis.persistence import AlertStart
from ergovision.monitor_ui.loop import _apply_event


def test_notify_alert_skipped_when_disabled(monkeypatch):
    called = []
    monkeypatch.setattr(
        "ergovision.monitor_ui.loop.notify_alert",
        lambda *args, **kwargs: called.append(args),
    )
    store = MagicMock()
    store.insert_alert.return_value = 7
    open_alerts = {}
    event = AlertStart("forward_lean", datetime(2026, 11, 16, 12, 0, 10), datetime(2026, 11, 16, 12, 0, 0))
    _apply_event(store, 1, open_alerts, event, notify=False)
    assert called == []
    assert open_alerts["forward_lean"] == 7


def test_notify_alert_runs_when_enabled(monkeypatch):
    called = []
    monkeypatch.setattr(
        "ergovision.monitor_ui.loop.notify_alert",
        lambda *args, **kwargs: called.append(args),
    )
    store = MagicMock()
    store.insert_alert.return_value = 8
    open_alerts = {}
    event = AlertStart("shoulder_elevation", datetime(2026, 11, 16, 12, 0, 10), datetime(2026, 11, 16, 12, 0, 0))
    _apply_event(store, 1, open_alerts, event, notify=True)
    assert called
    assert "Ombros elevados" in called[0][1]
