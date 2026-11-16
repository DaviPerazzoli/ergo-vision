from ergovision.analysis.metrics import FrameMetrics, PosePoints

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
WINDOW = "ErgoVision"


def draw_overlay(frame, points: PosePoints, metrics: FrameMetrics, lines: list[str]):
    import cv2

    canvas = frame.copy()
    color = (40, 160, 70)
    if any(
        flag is True
        for flag in (
            metrics.head_lateral_bad,
            metrics.forward_lean_bad,
            metrics.shoulder_asymmetry_bad,
            metrics.shoulder_elevation_bad,
            metrics.proximity_bad,
        )
    ):
        color = (40, 40, 200)
    _draw_skeleton(canvas, points, color)
    _draw_text(canvas, lines)
    return canvas


def _draw_skeleton(canvas, points: PosePoints, color) -> None:
    import cv2

    pairs = (
        (points.left_ear, points.left_shoulder),
        (points.right_ear, points.right_shoulder),
        (points.left_shoulder, points.right_shoulder),
        (points.left_ear, points.right_ear),
    )
    for start, end in pairs:
        if start is None or end is None:
            continue
        cv2.line(canvas, (int(start.x), int(start.y)), (int(end.x), int(end.y)), color, 2)
    for landmark in (points.left_ear, points.right_ear, points.nose, points.left_shoulder, points.right_shoulder):
        if landmark is None:
            continue
        cv2.circle(canvas, (int(landmark.x), int(landmark.y)), 4, color, -1)


def _draw_text(canvas, lines: list[str]) -> None:
    try:
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
    except ImportError:
        _draw_text_ascii(canvas, lines)
        return
    try:
        font = ImageFont.truetype(FONT_PATH, 18)
    except OSError:
        _draw_text_ascii(canvas, lines)
        return
    image = Image.fromarray(canvas[:, :, ::-1])
    draw = ImageDraw.Draw(image)
    y = 12
    for line in lines:
        draw.text((12, y), line, font=font, fill=(20, 20, 20))
        y += 24
    array = np.array(image)
    canvas[:, :, :] = array[:, :, ::-1]


def _draw_text_ascii(canvas, lines: list[str]) -> None:
    import cv2

    y = 24
    for line in lines:
        safe = line.encode("ascii", "replace").decode("ascii")
        cv2.putText(canvas, safe, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 2, cv2.LINE_AA)
        y += 22


def show(frame) -> int:
    import cv2

    cv2.imshow(WINDOW, frame)
    return cv2.waitKey(1) & 0xFF


def close_window() -> None:
    import cv2

    cv2.destroyWindow(WINDOW)
