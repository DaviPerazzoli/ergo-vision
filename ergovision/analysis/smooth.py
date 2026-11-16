"""Média exponencial curta para amortecer o ruído do eixo z do MediaPipe."""

from ergovision.analysis.thresholds import SMOOTH_HALF_LIFE_S


class EmaSmoother:
    def __init__(self, half_life_s: float = SMOOTH_HALF_LIFE_S):
        self.half_life_s = half_life_s
        self._values: dict[str, float] = {}

    def update(self, key: str, value: float | None, dt: float) -> float | None:
        if value is None:
            self._values.pop(key, None)
            return None
        prev = self._values.get(key)
        if prev is None or dt <= 0 or self.half_life_s <= 0:
            self._values[key] = value
            return value
        alpha = 1.0 - (0.5 ** (dt / self.half_life_s))
        smoothed = prev + alpha * (value - prev)
        self._values[key] = smoothed
        return smoothed

    def reset(self) -> None:
        self._values.clear()
