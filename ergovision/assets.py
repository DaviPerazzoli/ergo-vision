import urllib.request

from ergovision.paths import POSE_MODEL_PATH, POSE_MODEL_URL


def ensure_pose_model() -> None:
    if POSE_MODEL_PATH.exists() and POSE_MODEL_PATH.stat().st_size > 0:
        return
    POSE_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Baixando modelo de pose para {POSE_MODEL_PATH} ...")
    urllib.request.urlretrieve(POSE_MODEL_URL, POSE_MODEL_PATH)


def main() -> None:
    ensure_pose_model()
    print(POSE_MODEL_PATH)


if __name__ == "__main__":
    main()
