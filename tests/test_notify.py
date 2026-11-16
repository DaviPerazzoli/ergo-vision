from ergovision.monitor_ui.notify import notify_alert


def test_notify_alert_returns_bool_without_raising(monkeypatch):
    monkeypatch.setattr("ergovision.monitor_ui.notify.platform.system", lambda: "Linux")
    monkeypatch.setattr("ergovision.monitor_ui.notify.shutil.which", lambda _: None)
    assert notify_alert("ErgoVision", "teste") is False

    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)

        class Result:
            returncode = 0

        return Result()

    monkeypatch.setattr("ergovision.monitor_ui.notify.shutil.which", lambda _: "/usr/bin/notify-send")
    monkeypatch.setattr("ergovision.monitor_ui.notify.subprocess.run", fake_run)
    assert notify_alert("ErgoVision", "Alerta: Ombros elevados") is True
    assert calls
    assert "suppress-sound" in " ".join(calls[0])
