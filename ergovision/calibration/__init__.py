"""Referência de proximidade por usuário. Uma calibração ativa por vez."""

from ergovision.storage.db import Store, iso_now


def current_reference(store: Store, user_id: int) -> float | None:
    return store.active_calibration(user_id)


def calibrate(store: Store, user_id: int, proximity_reference: float, created_at: str | None = None) -> float:
    store.set_calibration(user_id, proximity_reference, created_at or iso_now())
    return proximity_reference
