from dataclasses import dataclass

from ergovision.analysis.geometry import (
    Point,
    Point3D,
    ear_shoulder_ratio,
    forward_axis_xz,
    forward_lean_deg,
    head_lateral_deg,
    midpoint,
    midpoint3,
    shoulder_span_px,
    shoulder_tilt_deg,
)
from ergovision.analysis.smooth import EmaSmoother
from ergovision.analysis.thresholds import (
    FORWARD_LEAN_DELTA_DEG,
    HEAD_LATERAL_DEG,
    MIN_LANDMARK_VISIBILITY,
    PROXIMITY_RATIO,
    SHOULDER_ASYMMETRY_DEG,
    SHOULDER_RAISE_RATIO,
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
class CalibrationRef:
    proximity_reference: float
    forward_lean_zero_deg: float | None = None
    forward_axis_x: float | None = None
    forward_axis_z: float | None = None
    ear_shoulder_ratio: float | None = None

    @property
    def has_forward_lean(self) -> bool:
        return (
            self.forward_lean_zero_deg is not None
            and self.forward_axis_x is not None
            and self.forward_axis_z is not None
        )

    @property
    def has_shoulder_elevation(self) -> bool:
        return self.ear_shoulder_ratio is not None and self.ear_shoulder_ratio > 0

    @property
    def forward_xz(self) -> tuple[float, float] | None:
        if not self.has_forward_lean:
            return None
        return (float(self.forward_axis_x), float(self.forward_axis_z))


@dataclass(frozen=True)
class PosePoints:
    left_ear: Landmark | None = None
    right_ear: Landmark | None = None
    nose: Landmark | None = None
    left_shoulder: Landmark | None = None
    right_shoulder: Landmark | None = None
    left_ear_w: Point3D | None = None
    right_ear_w: Point3D | None = None
    nose_w: Point3D | None = None
    left_shoulder_w: Point3D | None = None
    right_shoulder_w: Point3D | None = None


@dataclass(frozen=True)
class FrameMetrics:
    pose_valid: bool
    head_lateral_deg: float | None
    forward_lean_deg: float | None
    forward_lean_delta_deg: float | None
    shoulder_asymmetry_deg: float | None
    ear_shoulder_ratio: float | None
    proximity_scale: float | None
    proximity_ratio: float | None
    head_lateral_bad: bool | None
    forward_lean_bad: bool | None
    shoulder_asymmetry_bad: bool | None
    shoulder_elevation_bad: bool | None
    proximity_bad: bool | None
    # Campos brutos úteis na calibração (antes do EMA).
    raw_forward_lean_deg: float | None = None
    raw_ear_shoulder_ratio: float | None = None
    raw_forward_axis_x: float | None = None
    raw_forward_axis_z: float | None = None

    @property
    def neck_angle(self) -> float | None:
        return self.head_lateral_deg

    @property
    def shoulder_tilt(self) -> float | None:
        return self.shoulder_asymmetry_deg

    @property
    def neck_bad(self) -> bool | None:
        return self.head_lateral_bad

    @property
    def shoulders_bad(self) -> bool | None:
        return self.shoulder_asymmetry_bad

    @property
    def good_overall(self) -> bool:
        if not self.pose_valid:
            return False
        flags = (
            self.head_lateral_bad,
            self.forward_lean_bad,
            self.shoulder_asymmetry_bad,
            self.shoulder_elevation_bad,
            self.proximity_bad,
        )
        if any(flag is True for flag in flags):
            return False
        # As métricas sem calibração ficam None e não bloqueiam.
        return self.head_lateral_bad is False and self.shoulder_asymmetry_bad is False


def _invalid() -> FrameMetrics:
    return FrameMetrics(
        pose_valid=False,
        head_lateral_deg=None,
        forward_lean_deg=None,
        forward_lean_delta_deg=None,
        shoulder_asymmetry_deg=None,
        ear_shoulder_ratio=None,
        proximity_scale=None,
        proximity_ratio=None,
        head_lateral_bad=None,
        forward_lean_bad=None,
        shoulder_asymmetry_bad=None,
        shoulder_elevation_bad=None,
        proximity_bad=None,
    )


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


def _world_if_image_ok(image: Landmark | None, world: Point3D | None) -> Point3D | None:
    if image is None or not image.usable() or world is None:
        return None
    return world


def capture_calibration(points: PosePoints, proximity_scale: float) -> CalibrationRef | None:
    """Monta a referência completa a partir do frame atual (postura reta)."""
    if proximity_scale <= 0:
        return None
    left = points.left_shoulder if points.left_shoulder and points.left_shoulder.usable() else None
    right = points.right_shoulder if points.right_shoulder and points.right_shoulder.usable() else None
    left_ear = points.left_ear if points.left_ear and points.left_ear.usable() else None
    right_ear = points.right_ear if points.right_ear and points.right_ear.usable() else None
    if left is None or right is None:
        return CalibrationRef(proximity_reference=proximity_scale)

    left_w = _world_if_image_ok(points.left_shoulder, points.left_shoulder_w)
    right_w = _world_if_image_ok(points.right_shoulder, points.right_shoulder_w)
    nose_w = _world_if_image_ok(points.nose, points.nose_w)
    left_ear_w = _world_if_image_ok(points.left_ear, points.left_ear_w)
    right_ear_w = _world_if_image_ok(points.right_ear, points.right_ear_w)

    forward_lean_zero = None
    axis_x = None
    axis_z = None
    if left_w is not None and right_w is not None:
        shoulder_mid = midpoint3(left_w, right_w)
        head_w = None
        if left_ear_w is not None and right_ear_w is not None:
            head_w = midpoint3(left_ear_w, right_ear_w)
        elif left_ear_w is not None:
            head_w = left_ear_w
        elif right_ear_w is not None:
            head_w = right_ear_w
        if nose_w is not None and head_w is not None:
            axis = forward_axis_xz(nose_w, shoulder_mid)
            forward_lean_zero = forward_lean_deg(shoulder_mid, head_w, axis)
            axis_x, axis_z = axis

    elev = None
    if left_ear is not None and right_ear is not None:
        elev = ear_shoulder_ratio(
            left_ear.as_point(),
            right_ear.as_point(),
            left.as_point(),
            right.as_point(),
        )
        if elev <= 0:
            elev = None

    return CalibrationRef(
        proximity_reference=proximity_scale,
        forward_lean_zero_deg=forward_lean_zero,
        forward_axis_x=axis_x,
        forward_axis_z=axis_z,
        ear_shoulder_ratio=elev,
    )


def evaluate_pose(
    points: PosePoints,
    calibration: CalibrationRef | float | None,
    smoother: EmaSmoother | None = None,
    dt: float = 0.033,
) -> FrameMetrics:
    """Classifica um frame. Métricas sem calibração ficam None (nem boas nem ruins)."""
    if isinstance(calibration, (int, float)):
        calibration = CalibrationRef(proximity_reference=float(calibration))

    left = points.left_shoulder if points.left_shoulder and points.left_shoulder.usable() else None
    right = points.right_shoulder if points.right_shoulder and points.right_shoulder.usable() else None
    if left is None or right is None:
        if smoother is not None:
            smoother.reset()
        return _invalid()

    head = _average_usable(points.left_ear, points.right_ear)
    if head is None:
        nose = _first_usable(points.nose)
        head = nose.as_point() if nose else None
    if head is None:
        if smoother is not None:
            smoother.reset()
        return _invalid()

    shoulders_mid = midpoint(left.as_point(), right.as_point())
    lateral = head_lateral_deg(head, shoulders_mid)
    tilt = shoulder_tilt_deg(left.as_point(), right.as_point())
    scale = shoulder_span_px(left.as_point(), right.as_point())
    lateral_bad = lateral > HEAD_LATERAL_DEG
    asymmetry_bad = tilt > SHOULDER_ASYMMETRY_DEG

    ratio = None
    proximity_bad = None
    if calibration is not None and calibration.proximity_reference > 0 and scale > 0:
        ratio = scale / calibration.proximity_reference
        proximity_bad = ratio >= PROXIMITY_RATIO

    raw_lean = None
    raw_elev = None
    raw_axis_x = None
    raw_axis_z = None
    lean = None
    lean_delta = None
    lean_bad = None
    elev = None
    elev_bad = None

    left_w = _world_if_image_ok(points.left_shoulder, points.left_shoulder_w)
    right_w = _world_if_image_ok(points.right_shoulder, points.right_shoulder_w)
    nose_w = _world_if_image_ok(points.nose, points.nose_w)
    left_ear_w = _world_if_image_ok(points.left_ear, points.left_ear_w)
    right_ear_w = _world_if_image_ok(points.right_ear, points.right_ear_w)

    if left_w is not None and right_w is not None:
        shoulder_mid_w = midpoint3(left_w, right_w)
        head_w = None
        if left_ear_w is not None and right_ear_w is not None:
            head_w = midpoint3(left_ear_w, right_ear_w)
        elif left_ear_w is not None:
            head_w = left_ear_w
        elif right_ear_w is not None:
            head_w = right_ear_w

        if head_w is not None and nose_w is not None:
            axis = None
            if calibration is not None and calibration.has_forward_lean:
                axis = calibration.forward_xz
            else:
                axis = forward_axis_xz(nose_w, shoulder_mid_w)
            if axis is not None:
                raw_axis_x, raw_axis_z = axis
                raw_lean = forward_lean_deg(shoulder_mid_w, head_w, axis)
                lean = raw_lean
                if smoother is not None:
                    lean = smoother.update("forward_lean", raw_lean, dt)
                if calibration is not None and calibration.has_forward_lean and lean is not None:
                    lean_delta = lean - float(calibration.forward_lean_zero_deg)
                    lean_bad = lean_delta >= FORWARD_LEAN_DELTA_DEG

    left_ear_img = points.left_ear if points.left_ear and points.left_ear.usable() else None
    right_ear_img = points.right_ear if points.right_ear and points.right_ear.usable() else None
    if left_ear_img is not None and right_ear_img is not None:
        raw_elev = ear_shoulder_ratio(
            left_ear_img.as_point(),
            right_ear_img.as_point(),
            left.as_point(),
            right.as_point(),
        )
        elev = raw_elev
        if smoother is not None:
            elev = smoother.update("ear_shoulder_ratio", raw_elev, dt)
        if (
            calibration is not None
            and calibration.has_shoulder_elevation
            and elev is not None
            and calibration.ear_shoulder_ratio
        ):
            elev_bad = elev <= float(calibration.ear_shoulder_ratio) * SHOULDER_RAISE_RATIO

    return FrameMetrics(
        pose_valid=True,
        head_lateral_deg=lateral,
        forward_lean_deg=lean,
        forward_lean_delta_deg=lean_delta,
        shoulder_asymmetry_deg=tilt,
        ear_shoulder_ratio=elev,
        proximity_scale=scale,
        proximity_ratio=ratio,
        head_lateral_bad=lateral_bad,
        forward_lean_bad=lean_bad,
        shoulder_asymmetry_bad=asymmetry_bad,
        shoulder_elevation_bad=elev_bad,
        proximity_bad=proximity_bad,
        raw_forward_lean_deg=raw_lean,
        raw_ear_shoulder_ratio=raw_elev,
        raw_forward_axis_x=raw_axis_x,
        raw_forward_axis_z=raw_axis_z,
    )
