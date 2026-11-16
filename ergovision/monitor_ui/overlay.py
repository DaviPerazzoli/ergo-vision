from ergovision.analysis.metrics import FrameMetrics, PosePoints

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
WINDOW = "ErgoVision"
_WINDOW_READY = False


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

    image = Image.fromarray(canvas[:, :, ::-1]).convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    padding = 10
    line_h = 24
    max_w = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        max_w = max(max_w, bbox[2] - bbox[0])
    box = (
        6,
        6,
        6 + max_w + padding * 2,
        6 + len(lines) * line_h + padding,
    )
    draw.rounded_rectangle(box, radius=8, fill=(0, 0, 0, 115))
    y = 12
    for line in lines:
        draw.text((12, y), line, font=font, fill=(245, 245, 245, 255))
        y += line_h
    blended = Image.alpha_composite(image, overlay).convert("RGB")
    array = np.array(blended)
    canvas[:, :, :] = array[:, :, ::-1]


def _draw_text_ascii(canvas, lines: list[str]) -> None:
    import cv2
    import numpy as np

    if not lines:
        return
    line_h = 22
    padding = 8
    max_w = max(len(line) for line in lines) * 10
    x1, y1 = 4, 4
    x2 = min(canvas.shape[1] - 1, x1 + max_w + padding * 2)
    y2 = min(canvas.shape[0] - 1, y1 + len(lines) * line_h + padding)
    region = canvas[y1:y2, x1:x2]
    shade = np.zeros_like(region)
    cv2.addWeighted(region, 0.55, shade, 0.45, 0, region)
    y = y1 + 18
    for line in lines:
        safe = line.encode("ascii", "replace").decode("ascii")
        cv2.putText(canvas, safe, (x1 + 8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (245, 245, 245), 2, cv2.LINE_AA)
        y += line_h


def show(frame) -> int:
    import cv2

    global _WINDOW_READY
    if not _WINDOW_READY:
        flags = cv2.WINDOW_NORMAL
        gui_normal = getattr(cv2, "WINDOW_GUI_NORMAL", 0)
        if gui_normal:
            flags |= gui_normal
        cv2.namedWindow(WINDOW, flags)
        # WINDOW_NORMAL começa minúscula; alinha ao frame (como o AUTOSIZE antigo).
        height, width = frame.shape[:2]
        cv2.resizeWindow(WINDOW, int(width), int(height))
        _WINDOW_READY = True
    cv2.imshow(WINDOW, frame)
    return cv2.waitKey(1) & 0xFF


def close_window() -> None:
    import cv2

    global _WINDOW_READY
    try:
        cv2.destroyWindow(WINDOW)
    except cv2.error:
        pass
    _WINDOW_READY = False
