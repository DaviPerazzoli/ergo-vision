import os
import time
from datetime import datetime

from ergovision.analysis.bucket import MinuteBucket, minute_key
from ergovision.analysis.metrics import evaluate_pose
from ergovision.analysis.persistence import ANOMALIES, ANOMALY_LABELS, AlertEnd, AlertStart, PersistenceTracker
from ergovision.analysis.smooth import EmaSmoother
from ergovision.calibration import calibrate, current_reference
from ergovision.capture.camera import open_camera, read_frame
from ergovision.gamification.rules import apply_streak, load_day_stats, recompute_user
from ergovision.monitor_ui.notify import notify_alert
from ergovision.monitor_ui.overlay import close_window, draw_overlay, show
from ergovision.paths import RUN_DIR
from ergovision.pose.landmarker import PoseEstimator
from ergovision.storage.db import Store, iso_now


def run_monitor(
    user_slug: str,
    db_path=None,
    camera_index: int = 0,
    notify: bool = False,
) -> int:
    store = Store(db_path)
    user = store.user_by_slug(user_slug)
    user_id = int(user["id"])
    session_id = store.start_session(user_id, "live")
    pid_path = RUN_DIR / "monitor.pid"
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    pid_path.write_text(str(os.getpid()))

    camera = open_camera(camera_index)
    pose = None
    tracker = PersistenceTracker()
    smoother = EmaSmoother()
    bucket: MinuteBucket | None = None
    open_alerts: dict[str, int] = {}
    reference = current_reference(store, user_id)
    corrected_until = 0.0
    was_alerting = False
    last = time.monotonic()
    fps_window = last
    fps_frames = 0
    fps = 0.0
    score_text = "—"
    score_checked = 0.0
    try:
        pose = PoseEstimator()
        while True:
            frame = read_frame(camera)
            now_mono = time.monotonic()
            dt = min(1.0, max(0.0, now_mono - last))
            last = now_mono
            now = datetime.now()
            if frame is None:
                continue
            points = pose.detect(frame, frame.shape[1], frame.shape[0])
            metrics = evaluate_pose(points, reference, smoother=smoother, dt=dt)
            alerting = False
            if metrics.pose_valid:
                for anomaly, is_bad in (
                    ("head_lateral", metrics.head_lateral_bad),
                    ("forward_lean", metrics.forward_lean_bad),
                    ("shoulder_asymmetry", metrics.shoulder_asymmetry_bad),
                    ("shoulder_elevation", metrics.shoulder_elevation_bad),
                    ("proximity", metrics.proximity_bad),
                ):
                    event = tracker.update(anomaly, is_bad, now)
                    _apply_event(store, session_id, open_alerts, event, notify=notify)
                    if event is not None and bucket is not None and isinstance(event, AlertStart):
                        bucket.note_alert()
                    if is_bad:
                        alerting = True
            else:
                for anomaly in ANOMALIES:
                    event = tracker.update(anomaly, None, now)
                    _apply_event(store, session_id, open_alerts, event, notify=notify)

            key = minute_key(now.isoformat(timespec="seconds"))
            if bucket is None or bucket.minute_start != key:
                if bucket is not None:
                    store.upsert_minute(session_id, bucket.as_row())
                bucket = MinuteBucket(key)
            bucket.add(dt, metrics)

            if was_alerting and not alerting and metrics.good_overall:
                corrected_until = now_mono + 3
            was_alerting = alerting

            fps_frames += 1
            if now_mono - fps_window >= 1:
                fps = fps_frames / (now_mono - fps_window)
                fps_frames = 0
                fps_window = now_mono
            if now_mono - score_checked >= 2:
                score_text = _today_score(store, user_id, now.date())
                score_checked = now_mono

            lines = _lines(metrics, alerting, open_alerts, corrected_until > now_mono, fps, score_text, reference)
            keycode = show(draw_overlay(frame, points, metrics, lines))
            if keycode in (ord("q"), 27):
                break
            if keycode == ord("c") and metrics.proximity_scale:
                reference = calibrate(store, user_id, points, metrics.proximity_scale, iso_now(now))
                smoother.reset()
        return 0
    finally:
        now = datetime.now()
        if bucket is not None and bucket.seconds_monitored > 0:
            store.upsert_minute(session_id, bucket.as_row())
        for event in tracker.close_all(now):
            _apply_event(store, session_id, open_alerts, event, notify=notify)
        store.end_session(session_id, iso_now(now))
        recompute_user(store.conn, user_id, now)
        if pose is not None:
            pose.close()
        camera.release()
        close_window()
        store.close()
        pid_path.unlink(missing_ok=True)


def _apply_event(
    store: Store,
    session_id: int,
    open_alerts: dict[str, int],
    event,
    notify: bool = False,
) -> None:
    if isinstance(event, AlertStart):
        open_alerts[event.anomaly] = store.insert_alert(
            session_id,
            event.anomaly,
            event.started_at.replace(microsecond=0).isoformat(timespec="seconds"),
        )
        if notify:
            label = ANOMALY_LABELS.get(event.anomaly, event.anomaly)
            notify_alert("ErgoVision", f"Alerta: {label}. Ajuste a postura.")
    elif isinstance(event, AlertEnd):
        alert_id = open_alerts.pop(event.anomaly, None)
        if alert_id is not None:
            store.close_alert(
                alert_id,
                event.ended_at.replace(microsecond=0).isoformat(timespec="seconds"),
                event.duration_s,
            )


def _today_score(store: Store, user_id: int, today) -> str:
    scored = [item for item in apply_streak(load_day_stats(store.conn, user_id)) if item.day == today]
    if not scored:
        return "—"
    return str(scored[0].score)


def _lines(metrics, alerting, open_alerts, corrected, fps, score, reference) -> list[str]:
    if not metrics.pose_valid:
        head = "Pose não encontrada. Ajuste luz e enquadramento."
    elif alerting or open_alerts:
        names = ", ".join(ANOMALY_LABELS[name] for name in open_alerts) or "postura"
        head = f"ALERTA: {names}"
    elif corrected:
        head = "Postura corrigida"
    else:
        head = "Postura ok"

    lateral = _metric("Lateral", metrics.head_lateral_bad, metrics.head_lateral_deg, "°")
    if reference is None or not reference.has_forward_lean:
        lean = "À frente: não calibrado"
    elif metrics.forward_lean_delta_deg is None:
        lean = "À frente: —"
    else:
        lean = _metric("À frente", metrics.forward_lean_bad, metrics.forward_lean_delta_deg, "°")
        if metrics.forward_lean_deg is not None:
            lean = f"{lean}  (ângulo {metrics.forward_lean_deg:.0f}°)"

    asym = _metric("Assimetria", metrics.shoulder_asymmetry_bad, metrics.shoulder_asymmetry_deg, "°")
    if reference is None or not reference.has_shoulder_elevation:
        elev = "Ombros elev.: não calibrado"
    elif metrics.ear_shoulder_ratio is None or reference.ear_shoulder_ratio is None:
        elev = "Ombros elev.: —"
    else:
        pct = 100.0 * metrics.ear_shoulder_ratio / float(reference.ear_shoulder_ratio)
        state = "ruim" if metrics.shoulder_elevation_bad else "ok"
        elev = f"Ombros elev.: {state} ({pct:.0f}% da calibração)"

    if reference is None:
        proximity = "Proximidade: não calibrado"
    else:
        proximity = _metric("Proximidade", metrics.proximity_bad, metrics.proximity_ratio, "×")

    return [
        head,
        lateral,
        lean,
        asym,
        elev,
        proximity,
        f"Score do dia: {score}    {fps:.0f} FPS",
        "c calibra postura neutra    q sai",
    ]


def _metric(name: str, bad: bool | None, value: float | None, suffix: str) -> str:
    if bad is None or value is None:
        return f"{name}: —"
    state = "ruim" if bad else "ok"
    if suffix == "°":
        return f"{name}: {state} ({value:.0f}{suffix})"
    if suffix == "×":
        return f"{name}: {state} ({value:.2f}{suffix})"
    return f"{name}: {state} ({value:.2f})"
