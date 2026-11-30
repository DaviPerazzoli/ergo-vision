from ergovision.analysis.geometry import (
    Point,
    Point3D,
    forward_axis_xz,
    forward_lean_deg,
    head_lateral_deg,
    neck_angle_deg,
    nose_shoulder_ratio,
    shoulder_tilt_deg,
)
from ergovision.analysis.metrics import CalibrationRef, Landmark, PosePoints, evaluate_pose
from ergovision.analysis.thresholds import (
    FORWARD_LEAN_DELTA_DEG,
    HEAD_LATERAL_DEG,
    NECK_ANGLE_DEG,
    PROXIMITY_RATIO,
    SHOULDER_ASYMMETRY_DEG,
    SHOULDER_RAISE_RATIO,
    SHOULDER_TILT_DEG,
)


def test_upright_neck_is_near_zero():
    ear = Point(0, 0)
    shoulder = Point(0, 100)
    assert head_lateral_deg(ear, shoulder) == 0
    assert neck_angle_deg(ear, shoulder) == 0


def test_horizontal_neck_is_ninety():
    assert head_lateral_deg(Point(100, 100), Point(0, 100)) == 90


def test_level_shoulders_are_zero():
    assert shoulder_tilt_deg(Point(0, 50), Point(100, 50)) == 0


def test_level_shoulders_facing_camera_are_not_180():
    tilt = shoulder_tilt_deg(Point(220, 80), Point(40, 80))
    assert tilt == 0
    tilted = shoulder_tilt_deg(Point(220, 80), Point(40, 90))
    assert 0 < tilted < 5


def test_known_shoulder_tilt():
    tilt = shoulder_tilt_deg(Point(0, 0), Point(100, 10))
    assert 5.6 < tilt < 5.8


def test_thresholds_match_docs():
    assert HEAD_LATERAL_DEG == 20
    assert NECK_ANGLE_DEG == 20
    assert SHOULDER_ASYMMETRY_DEG == 5
    assert SHOULDER_TILT_DEG == 5
    assert FORWARD_LEAN_DELTA_DEG == 8
    assert SHOULDER_RAISE_RATIO == 0.96
    assert PROXIMITY_RATIO == 1.20


def test_forward_lean_increases_when_head_moves_toward_camera():
    shoulders = Point3D(0.0, 0.0, 0.0)
    upright = Point3D(0.0, 0.20, 0.0)
    hunched = Point3D(0.0, 0.18, -0.08)
    axis = (0.0, -1.0)
    assert abs(forward_lean_deg(shoulders, upright, axis)) < 1
    assert forward_lean_deg(shoulders, hunched, axis) > 20


def test_forward_axis_follows_nose():
    shoulders = Point3D(0.0, 0.0, 0.0)
    nose = Point3D(0.0, 0.05, -0.10)
    axis = forward_axis_xz(nose, shoulders)
    assert axis[1] < 0


def test_nose_shoulder_ratio_drops_when_shoulders_rise():
    nose = Point(200, 30)
    left_s = Point(100, 120)
    right_s = Point(300, 120)
    relaxed = nose_shoulder_ratio(nose, left_s, right_s)
    shrugged = nose_shoulder_ratio(nose, Point(100, 100), Point(300, 100))
    assert shrugged < relaxed * SHOULDER_RAISE_RATIO


def _pose(ear_y=40, nose_y=30, shoulder_y=120, right_y=None, span=200, world=False, lean_z=0.0):
    right_y = shoulder_y if right_y is None else right_y
    points = PosePoints(
        left_ear=Landmark(100, ear_y),
        right_ear=Landmark(100 + span, ear_y),
        nose=Landmark(100 + span / 2, nose_y),
        left_shoulder=Landmark(100, shoulder_y),
        right_shoulder=Landmark(100 + span, right_y),
    )
    if not world:
        return points
    return PosePoints(
        left_ear=points.left_ear,
        right_ear=points.right_ear,
        nose=points.nose,
        left_shoulder=points.left_shoulder,
        right_shoulder=points.right_shoulder,
        left_ear_w=Point3D(-0.12, 0.18, lean_z),
        right_ear_w=Point3D(0.12, 0.18, lean_z),
        nose_w=Point3D(0.0, 0.20, lean_z - 0.05),
        left_shoulder_w=Point3D(-0.15, 0.0, 0.0),
        right_shoulder_w=Point3D(0.15, 0.0, 0.0),
    )


def test_good_posture_within_thresholds():
    # nose 30, shoulder 120, span 200 → razão 0.45
    calib = CalibrationRef(
        proximity_reference=200,
        forward_lean_zero_deg=0.0,
        forward_axis_x=0.0,
        forward_axis_z=-1.0,
        ear_shoulder_ratio=0.45,
    )
    metrics = evaluate_pose(_pose(world=True), calib)
    assert metrics.pose_valid
    assert metrics.head_lateral_bad is False
    assert metrics.shoulder_asymmetry_bad is False
    assert metrics.proximity_bad is False
    assert metrics.forward_lean_bad is False
    assert metrics.shoulder_elevation_bad is False
    assert metrics.good_overall


def test_head_lateral_above_20_is_bad():
    straight = evaluate_pose(_pose(), None)
    assert straight.head_lateral_deg == 0
    leaning = evaluate_pose(
        PosePoints(
            nose=Landmark(100 + 100, 100),
            left_shoulder=Landmark(0, 100),
            right_shoulder=Landmark(80, 100),
        ),
        None,
    )
    assert leaning.head_lateral_deg == 90
    assert leaning.head_lateral_bad is True


def test_forward_lean_bad_at_eight_degrees_delta():
    upright = _pose(world=True, lean_z=0.0)
    hunched = _pose(world=True, lean_z=-0.028)
    without = evaluate_pose(hunched, None)
    assert without.forward_lean_bad is None
    zero = evaluate_pose(upright, None)
    calib = CalibrationRef(
        proximity_reference=200,
        forward_lean_zero_deg=zero.raw_forward_lean_deg or 0.0,
        forward_axis_x=0.0,
        forward_axis_z=-1.0,
        ear_shoulder_ratio=0.45,
    )
    bad = evaluate_pose(hunched, calib)
    assert bad.forward_lean_delta_deg is not None
    assert bad.forward_lean_delta_deg >= FORWARD_LEAN_DELTA_DEG
    assert bad.forward_lean_bad is True
    # A webcam de cima empurra o desvio para o negativo; o módulo também marca.
    backward = _pose(world=True, lean_z=0.028)
    negative = evaluate_pose(backward, calib)
    assert negative.forward_lean_delta_deg is not None
    assert negative.forward_lean_delta_deg <= -FORWARD_LEAN_DELTA_DEG
    assert negative.forward_lean_bad is True


def test_shoulder_elevation_bad_at_four_percent_shrink():
    relaxed = _pose(nose_y=30, shoulder_y=120, world=True)
    # distância 90 → 85.5 (~5% a menos, além do corte 4%)
    shrugged = _pose(nose_y=30, shoulder_y=115.5, world=True)
    # ~3% a menos: 90 * 0.97 = 87.3
    still_ok = _pose(nose_y=30, shoulder_y=117.3, world=True)
    base = evaluate_pose(relaxed, None)
    calib = CalibrationRef(
        proximity_reference=200,
        forward_lean_zero_deg=0.0,
        forward_axis_x=0.0,
        forward_axis_z=-1.0,
        ear_shoulder_ratio=base.raw_ear_shoulder_ratio,
    )
    bad = evaluate_pose(shrugged, calib)
    assert bad.shoulder_elevation_bad is True
    assert bad.ear_shoulder_ratio <= calib.ear_shoulder_ratio * SHOULDER_RAISE_RATIO
    ok = evaluate_pose(still_ok, calib)
    assert ok.shoulder_elevation_bad is False
    assert ok.ear_shoulder_ratio > calib.ear_shoulder_ratio * SHOULDER_RAISE_RATIO


def test_proximity_uses_calibration_ratio():
    close = evaluate_pose(_pose(span=240), CalibrationRef(200))
    assert close.proximity_ratio == 1.2
    assert close.proximity_bad is True
    nearer = evaluate_pose(_pose(span=270), CalibrationRef(200))
    assert nearer.proximity_ratio == 1.35
    assert nearer.proximity_bad is True
    same = evaluate_pose(_pose(span=200), CalibrationRef(200))
    assert same.proximity_bad is False
    slight = evaluate_pose(_pose(span=230), CalibrationRef(200))
    assert slight.proximity_ratio == 1.15
    assert slight.proximity_bad is False


def test_without_calibration_proximity_does_not_block_good_posture():
    metrics = evaluate_pose(_pose(), None)
    assert metrics.proximity_bad is None
    assert metrics.forward_lean_bad is None
    assert metrics.shoulder_elevation_bad is None
    assert metrics.good_overall is True


def test_missing_shoulders_is_invalid():
    metrics = evaluate_pose(PosePoints(nose=Landmark(1, 1)), None)
    assert metrics.pose_valid is False
    assert metrics.good_overall is False
