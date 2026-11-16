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
    seconds_bad_head_lateral: float = 0.0
    seconds_bad_forward_lean: float = 0.0
    seconds_bad_shoulder_asymmetry: float = 0.0
    seconds_bad_shoulder_elevation: float = 0.0
    seconds_bad_proximity: float = 0.0
    _lateral_sum: float = 0.0
    _lateral_seconds: float = 0.0
    _lean_sum: float = 0.0
    _lean_seconds: float = 0.0
    _asym_sum: float = 0.0
    _asym_seconds: float = 0.0
    _elev_sum: float = 0.0
    _elev_seconds: float = 0.0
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
        if metrics.head_lateral_bad:
            self.seconds_bad_head_lateral += dt
        if metrics.forward_lean_bad:
            self.seconds_bad_forward_lean += dt
        if metrics.shoulder_asymmetry_bad:
            self.seconds_bad_shoulder_asymmetry += dt
        if metrics.shoulder_elevation_bad:
            self.seconds_bad_shoulder_elevation += dt
        if metrics.proximity_bad:
            self.seconds_bad_proximity += dt
        if metrics.head_lateral_deg is not None:
            self._lateral_sum += metrics.head_lateral_deg * dt
            self._lateral_seconds += dt
        if metrics.forward_lean_delta_deg is not None:
            self._lean_sum += metrics.forward_lean_delta_deg * dt
            self._lean_seconds += dt
        if metrics.shoulder_asymmetry_deg is not None:
            self._asym_sum += metrics.shoulder_asymmetry_deg * dt
            self._asym_seconds += dt
        if metrics.ear_shoulder_ratio is not None:
            self._elev_sum += metrics.ear_shoulder_ratio * dt
            self._elev_seconds += dt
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
            "seconds_bad_head_lateral": int(round(min(60, self.seconds_bad_head_lateral))),
            "seconds_bad_forward_lean": int(round(min(60, self.seconds_bad_forward_lean))),
            "seconds_bad_shoulder_asymmetry": int(round(min(60, self.seconds_bad_shoulder_asymmetry))),
            "seconds_bad_shoulder_elevation": int(round(min(60, self.seconds_bad_shoulder_elevation))),
            "seconds_bad_proximity": int(round(min(60, self.seconds_bad_proximity))),
            "avg_head_lateral_deg": self._avg(self._lateral_sum, self._lateral_seconds),
            "avg_forward_lean_delta_deg": self._avg(self._lean_sum, self._lean_seconds),
            "avg_shoulder_asymmetry_deg": self._avg(self._asym_sum, self._asym_seconds),
            "avg_ear_shoulder_ratio": self._avg(self._elev_sum, self._elev_seconds),
            "avg_proximity_ratio": self._avg(self._prox_sum, self._prox_seconds),
            "alerts_started": self.alerts_started,
        }
