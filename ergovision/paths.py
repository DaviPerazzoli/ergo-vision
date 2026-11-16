from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "ergovision.db"
MODELS_DIR = ROOT / "models"
POSE_MODEL_PATH = MODELS_DIR / "pose_landmarker_lite.task"
STATIC_DIR = ROOT / "dashboard" / "static"
RUN_DIR = ROOT / ".run"

HOST = "127.0.0.1"
PORT = 8765
DASHBOARD_URL = f"http://{HOST}:{PORT}"

POSE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
)
