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
        return PosePoints(
            left_ear=_point(landmarks, LEFT_EAR, width, height),
            right_ear=_point(landmarks, RIGHT_EAR, width, height),
            nose=_point(landmarks, NOSE, width, height),
            left_shoulder=_point(landmarks, LEFT_SHOULDER, width, height),
            right_shoulder=_point(landmarks, RIGHT_SHOULDER, width, height),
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
