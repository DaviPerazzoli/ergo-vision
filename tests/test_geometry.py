from ergovision.analysis.geometry import Point, neck_angle_deg, shoulder_tilt_deg
from ergovision.analysis.metrics import Landmark, PosePoints, evaluate_pose
from ergovision.analysis.thresholds import NECK_ANGLE_DEG, PROXIMITY_RATIO, SHOULDER_TILT_DEG


def test_upright_neck_is_near_zero():
    ear = Point(0, 0)
    shoulder = Point(0, 100)
    assert neck_angle_deg(ear, shoulder) == 0


def test_horizontal_neck_is_ninety():
    assert neck_angle_deg(Point(100, 100), Point(0, 100)) == 90


def test_level_shoulders_are_zero():
    assert shoulder_tilt_deg(Point(0, 50), Point(100, 50)) == 0


def test_level_shoulders_facing_camera_are_not_180():
    # Ombro esquerdo da pessoa à direita da imagem, como no MediaPipe de frente.
    tilt = shoulder_tilt_deg(Point(220, 80), Point(40, 80))
    assert tilt == 0
    tilted = shoulder_tilt_deg(Point(220, 80), Point(40, 90))
    assert 0 < tilted < 5


def test_known_shoulder_tilt():
    tilt = shoulder_tilt_deg(Point(0, 0), Point(100, 10))
    assert 5.6 < tilt < 5.8


def test_thresholds_match_docs():
    assert NECK_ANGLE_DEG == 20
    assert SHOULDER_TILT_DEG == 5
    assert PROXIMITY_RATIO == 1.35


def _pose(ear_y=40, right_y=120, span=200):
    return PosePoints(
        left_ear=Landmark(100, ear_y),
        right_ear=Landmark(100 + span, ear_y),
        left_shoulder=Landmark(100, 120),
        right_shoulder=Landmark(100 + span, right_y),
    )


def test_good_posture_within_thresholds():
    metrics = evaluate_pose(_pose(), proximity_reference=200)
    assert metrics.pose_valid
    assert metrics.neck_bad is False
    assert metrics.shoulders_bad is False
    assert metrics.proximity_bad is False
    assert metrics.good_overall


def test_neck_above_20_is_bad_and_exact_20_is_ok():
    straight = evaluate_pose(_pose(), None)
    assert straight.neck_angle == 0
    leaning = evaluate_pose(
        PosePoints(
            nose=Landmark(100 + 100, 100),
            left_shoulder=Landmark(0, 100),
            right_shoulder=Landmark(80, 100),
        ),
        None,
    )
    assert leaning.neck_angle == 90
    assert leaning.neck_bad is True


def test_proximity_uses_calibration_ratio():
    close = evaluate_pose(_pose(span=270), proximity_reference=200)
    assert close.proximity_ratio == 1.35
    assert close.proximity_bad is True
    same = evaluate_pose(_pose(span=200), proximity_reference=200)
    assert same.proximity_bad is False


def test_without_calibration_proximity_does_not_block_good_posture():
    metrics = evaluate_pose(_pose(), None)
    assert metrics.proximity_bad is None
    assert metrics.good_overall is True


def test_missing_shoulders_is_invalid():
    metrics = evaluate_pose(PosePoints(nose=Landmark(1, 1)), None)
    assert metrics.pose_valid is False
    assert metrics.good_overall is False
