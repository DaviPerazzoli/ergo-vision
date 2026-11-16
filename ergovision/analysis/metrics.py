from dataclasses import dataclass

from ergovision.analysis.geometry import Point, midpoint, neck_angle_deg, shoulder_span_px, shoulder_tilt_deg
from ergovision.analysis.thresholds import (
    MIN_LANDMARK_VISIBILITY,
    NECK_ANGLE_DEG,
    PROXIMITY_RATIO,
    SHOULDER_TILT_DEG,
)


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float
    visibility: float = 1.0

    def usable(self) -> bool:
        return self.visibility >= MIN_LANDMARK_VISIBILITY

    def as_point(self) -> Point:
        return Point(self.x, self.y)


@dataclass(frozen=True)
class PosePoints:
    left_ear: Landmark | None = None
    right_ear: Landmark | None = None
    nose: Landmark | None = None
    left_shoulder: Landmark | None = None
    right_shoulder: Landmark | None = None


@dataclass(frozen=True)
class FrameMetrics:
    pose_valid: bool
    neck_angle: float | None
    shoulder_tilt: float | None
    proximity_scale: float | None
    proximity_ratio: float | None
    neck_bad: bool | None
    shoulders_bad: bool | None
    proximity_bad: bool | None

    @property
    def good_overall(self) -> bool:
        if not self.pose_valid:
            return False
        if self.neck_bad or self.shoulders_bad or self.proximity_bad:
            return False
        return self.neck_bad is False and self.shoulders_bad is False


def _first_usable(*landmarks: Landmark | None) -> Landmark | None:
    for landmark in landmarks:
        if landmark is not None and landmark.usable():
            return landmark
    return None


def _average_usable(a: Landmark | None, b: Landmark | None) -> Point | None:
    usable = [lm for lm in (a, b) if lm is not None and lm.usable()]
    if not usable:
        return None
    if len(usable) == 1:
        return usable[0].as_point()
    return midpoint(usable[0].as_point(), usable[1].as_point())


def evaluate_pose(points: PosePoints, proximity_reference: float | None) -> FrameMetrics:
    """Classifica um frame. Proximidade sem calibração não é ruim nem boa."""
    left = points.left_shoulder if points.left_shoulder and points.left_shoulder.usable() else None
    right = points.right_shoulder if points.right_shoulder and points.right_shoulder.usable() else None
    if left is None or right is None:
        return FrameMetrics(False, None, None, None, None, None, None, None)

    head = _average_usable(points.left_ear, points.right_ear)
    if head is None:
        nose = _first_usable(points.nose)
        head = nose.as_point() if nose else None
    if head is None:
        return FrameMetrics(False, None, None, None, None, None, None, None)

    shoulders_mid = midpoint(left.as_point(), right.as_point())
    neck = neck_angle_deg(head, shoulders_mid)
    tilt = shoulder_tilt_deg(left.as_point(), right.as_point())
    scale = shoulder_span_px(left.as_point(), right.as_point())
    neck_bad = neck > NECK_ANGLE_DEG
    shoulders_bad = tilt > SHOULDER_TILT_DEG

    ratio = None
    proximity_bad = None
    if proximity_reference and proximity_reference > 0 and scale > 0:
        ratio = scale / proximity_reference
        proximity_bad = ratio >= PROXIMITY_RATIO

    return FrameMetrics(
        pose_valid=True,
        neck_angle=neck,
        shoulder_tilt=tilt,
        proximity_scale=scale,
        proximity_ratio=ratio,
        neck_bad=neck_bad,
        shoulders_bad=shoulders_bad,
        proximity_bad=proximity_bad,
    )
