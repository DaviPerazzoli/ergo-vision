"""Calibração de postura neutra por usuário. Uma calibração ativa por vez."""

from ergovision.analysis.metrics import CalibrationRef, PosePoints, capture_calibration
from ergovision.storage.db import Store, iso_now


def current_reference(store: Store, user_id: int) -> CalibrationRef | None:
    return store.active_calibration(user_id)


def calibrate(
    store: Store,
    user_id: int,
    points: PosePoints,
    proximity_scale: float,
    created_at: str | None = None,
) -> CalibrationRef:
    ref = capture_calibration(points, proximity_scale)
    if ref is None:
        raise ValueError("não foi possível calibrar neste frame")
    store.set_calibration(user_id, ref, created_at or iso_now())
    return ref
