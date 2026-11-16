from dataclasses import dataclass

from ergovision.analysis.metrics import FrameMetrics


def minute_key(stamp: str) -> str:
    """`YYYY-MM-DDTHH:MM:SS` ou já truncado → `YYYY-MM-DDTHH:MM`."""
    return stamp[:16]


@dataclass
class MinuteBucket:
    minute_start: str
    seconds_monitored: float = 0.0
    seconds_pose_valid: float = 0.0
    seconds_good_overall: float = 0.0
    seconds_bad_neck: float = 0.0
    seconds_bad_shoulders: float = 0.0
    seconds_bad_proximity: float = 0.0
    _neck_sum: float = 0.0
    _neck_seconds: float = 0.0
    _shoulder_sum: float = 0.0
    _shoulder_seconds: float = 0.0
    _prox_sum: float = 0.0
    _prox_seconds: float = 0.0
    alerts_started: int = 0

    def add(self, dt: float, metrics: FrameMetrics) -> None:
        if dt <= 0:
            return
        self.seconds_monitored += dt
        if not metrics.pose_valid:
            return
        self.seconds_pose_valid += dt
        if metrics.good_overall:
            self.seconds_good_overall += dt
        if metrics.neck_bad:
            self.seconds_bad_neck += dt
        if metrics.shoulders_bad:
            self.seconds_bad_shoulders += dt
        if metrics.proximity_bad:
            self.seconds_bad_proximity += dt
        if metrics.neck_angle is not None:
            self._neck_sum += metrics.neck_angle * dt
            self._neck_seconds += dt
        if metrics.shoulder_tilt is not None:
            self._shoulder_sum += metrics.shoulder_tilt * dt
            self._shoulder_seconds += dt
        if metrics.proximity_ratio is not None:
            self._prox_sum += metrics.proximity_ratio * dt
            self._prox_seconds += dt

    def note_alert(self) -> None:
        self.alerts_started += 1

    def _avg(self, total: float, seconds: float) -> float | None:
        if seconds <= 0:
            return None
        return total / seconds

    def as_row(self) -> dict:
        return {
            "minute_start": self.minute_start,
            "seconds_monitored": int(round(min(60, self.seconds_monitored))),
            "seconds_pose_valid": int(round(min(60, self.seconds_pose_valid))),
            "seconds_good_overall": int(round(min(60, self.seconds_good_overall))),
            "seconds_bad_neck": int(round(min(60, self.seconds_bad_neck))),
            "seconds_bad_shoulders": int(round(min(60, self.seconds_bad_shoulders))),
            "seconds_bad_proximity": int(round(min(60, self.seconds_bad_proximity))),
            "avg_neck_angle": self._avg(self._neck_sum, self._neck_seconds),
            "avg_shoulder_delta": self._avg(self._shoulder_sum, self._shoulder_seconds),
            "avg_proximity_ratio": self._avg(self._prox_sum, self._prox_seconds),
            "alerts_started": self.alerts_started,
        }
