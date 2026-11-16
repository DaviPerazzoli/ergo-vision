from ergovision.analysis.geometry import Point3D
from ergovision.analysis.metrics import Landmark, PosePoints
from ergovision.assets import ensure_pose_model
from ergovision.paths import POSE_MODEL_PATH

LEFT_EAR = 7
RIGHT_EAR = 8
NOSE = 0
LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12


class PoseEstimator:
    def __init__(self):
        ensure_pose_model()
        import mediapipe as mp
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision

        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=str(POSE_MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._mp = mp
        self._landmarker = vision.PoseLandmarker.create_from_options(options)
        self._timestamp_ms = 0

    def detect(self, frame_bgr, width: int, height: int) -> PosePoints:
        import cv2

        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb)
        self._timestamp_ms += 33
        result = self._landmarker.detect_for_video(image, self._timestamp_ms)
        if not result.pose_landmarks:
            return PosePoints()
        landmarks = result.pose_landmarks[0]
        world = result.pose_world_landmarks[0] if result.pose_world_landmarks else None
        return PosePoints(
            left_ear=_point(landmarks, LEFT_EAR, width, height),
            right_ear=_point(landmarks, RIGHT_EAR, width, height),
            nose=_point(landmarks, NOSE, width, height),
            left_shoulder=_point(landmarks, LEFT_SHOULDER, width, height),
            right_shoulder=_point(landmarks, RIGHT_SHOULDER, width, height),
            left_ear_w=_world(world, LEFT_EAR),
            right_ear_w=_world(world, RIGHT_EAR),
            nose_w=_world(world, NOSE),
            left_shoulder_w=_world(world, LEFT_SHOULDER),
            right_shoulder_w=_world(world, RIGHT_SHOULDER),
        )

    def close(self) -> None:
        self._landmarker.close()


def _point(landmarks, index: int, width: int, height: int) -> Landmark | None:
    if index >= len(landmarks):
        return None
    landmark = landmarks[index]
    visibility = getattr(landmark, "visibility", None)
    if visibility is None:
        visibility = getattr(landmark, "presence", 1.0) or 0.0
    return Landmark(landmark.x * width, landmark.y * height, float(visibility))


def _world(landmarks, index: int) -> Point3D | None:
    if landmarks is None or index >= len(landmarks):
        return None
    landmark = landmarks[index]
    return Point3D(float(landmark.x), float(landmark.y), float(landmark.z))
