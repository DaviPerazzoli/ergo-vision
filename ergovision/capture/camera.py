class CameraError(RuntimeError):
    pass


def open_camera(index: int = 0):
    import cv2

    camera = cv2.VideoCapture(index)
    if not camera.isOpened():
        camera.release()
        raise CameraError(
            f"Não foi possível abrir a webcam (índice {index}). "
            "Confira se ela está livre e conectada."
        )
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera


def read_frame(camera):
    import cv2

    ok, frame = camera.read()
    if not ok or frame is None:
        return None
    return cv2.resize(frame, (640, 480))
