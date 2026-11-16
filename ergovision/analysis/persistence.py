from dataclasses import dataclass
from datetime import datetime

from ergovision.analysis.thresholds import ALERT_PERSISTENCE_S

ANOMALIES = (
    "head_lateral",
    "forward_lean",
    "shoulder_asymmetry",
    "shoulder_elevation",
    "proximity",
)

ANOMALY_LABELS = {
    "head_lateral": "Inclinação lateral",
    "forward_lean": "Inclinação à frente",
    "shoulder_asymmetry": "Assimetria dos ombros",
    "shoulder_elevation": "Ombros elevados",
    "proximity": "Proximidade",
}


@dataclass(frozen=True)
class AlertStart:
    anomaly: str
    started_at: datetime
    episode_started_at: datetime


@dataclass(frozen=True)
class AlertEnd:
    anomaly: str
    ended_at: datetime
    duration_s: float
    episode_started_at: datetime


@dataclass
class _Episode:
    started_at: datetime
    alerted: bool = False


class PersistenceTracker:
    """Um timer independente por anomalia. Pose inválida ou postura boa zera o timer."""

    def __init__(self, persistence_s: float = ALERT_PERSISTENCE_S):
        self.persistence_s = persistence_s
        self._open: dict[str, _Episode] = {}

    def update(self, anomaly: str, is_bad: bool | None, now: datetime) -> AlertStart | AlertEnd | None:
        if anomaly not in ANOMALIES:
            raise ValueError(anomaly)
        if not is_bad:
            return self._close(anomaly, now)
        episode = self._open.get(anomaly)
        if episode is None:
            self._open[anomaly] = _Episode(started_at=now)
            return None
        elapsed = (now - episode.started_at).total_seconds()
        if not episode.alerted and elapsed >= self.persistence_s:
            episode.alerted = True
            return AlertStart(anomaly, now, episode.started_at)
        return None

    def close_all(self, now: datetime) -> list[AlertEnd]:
        ended = []
        for anomaly in list(self._open):
            event = self._close(anomaly, now)
            if event is not None:
                ended.append(event)
        return ended

    def _close(self, anomaly: str, now: datetime) -> AlertEnd | None:
        episode = self._open.pop(anomaly, None)
        if episode is None or not episode.alerted:
            return None
        duration = max(0.0, (now - episode.started_at).total_seconds())
        return AlertEnd(anomaly, now, duration, episode.started_at)
