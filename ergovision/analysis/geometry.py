import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Point3D:
    x: float
    y: float
    z: float


def head_lateral_deg(ear: Point, shoulder_mid: Point) -> float:
    """Ângulo absoluto entre o eixo orelha–ombro e a vertical da imagem.

    Coordenadas com y crescendo para baixo. 0° é a orelha exatamente acima
    do meio dos ombros.
    """
    dx = ear.x - shoulder_mid.x
    dy = ear.y - shoulder_mid.y
    if dx == 0 and dy == 0:
        return 0.0
    return abs(math.degrees(math.atan2(dx, -dy)))


# Alias do nome antigo (v1).
neck_angle_deg = head_lateral_deg


def shoulder_tilt_deg(left: Point, right: Point) -> float:
    """Menor desvio da linha dos ombros em relação à horizontal, entre 0° e 90°.

    De frente para a câmera, o ombro esquerdo da pessoa fica à direita da imagem.
    Sem dobrar o ângulo, uma linha nivelada nessa ordem vira 180°.
    """
    dx = right.x - left.x
    dy = right.y - left.y
    if dx == 0 and dy == 0:
        return 0.0
    angle = abs(math.degrees(math.atan2(dy, dx)))
    if angle > 90:
        angle = 180 - angle
    return angle


def shoulder_span_px(left: Point, right: Point) -> float:
    return math.hypot(right.x - left.x, right.y - left.y)


def midpoint(a: Point, b: Point) -> Point:
    return Point((a.x + b.x) / 2, (a.y + b.y) / 2)


def midpoint3(a: Point3D, b: Point3D) -> Point3D:
    return Point3D((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)


def distance3(a: Point3D, b: Point3D) -> float:
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2)


def forward_axis_xz(nose: Point3D, shoulder_mid: Point3D) -> tuple[float, float]:
    """Direção horizontal do ombro ao nariz (para a câmera), no plano xz.

    Não depende do sinal absoluto de z do MediaPipe: na calibração o nariz
    define o que é “para a frente” naquela abertura de tela.
    """
    fx = nose.x - shoulder_mid.x
    fz = nose.z - shoulder_mid.z
    mag = math.hypot(fx, fz)
    if mag < 1e-6:
        return (0.0, -1.0)
    return (fx / mag, fz / mag)


def forward_lean_deg(
    shoulder_mid: Point3D,
    head: Point3D,
    forward_xz: tuple[float, float],
) -> float:
    """Inclinação sagital do vetor ombro→cabeça em relação à vertical do mundo.

    Positivo quando a cabeça avança na direção `forward_xz` (para a câmera).
    MediaPipe world: y aponta para cima.
    """
    vx = head.x - shoulder_mid.x
    vy = head.y - shoulder_mid.y
    vz = head.z - shoulder_mid.z
    forward = vx * forward_xz[0] + vz * forward_xz[1]
    if abs(vy) < 1e-9 and abs(forward) < 1e-9:
        return 0.0
    return math.degrees(math.atan2(forward, vy))


def nose_shoulder_ratio(
    nose: Point,
    left_shoulder: Point,
    right_shoulder: Point,
) -> float:
    """Distância vertical média nariz–ombro (pixels) / largura dos ombros.

    O nariz não sobe com o headphone; quando os ombros sobem na foto, a
    distância encolhe. Usa só a imagem.
    """
    span = shoulder_span_px(left_shoulder, right_shoulder)
    if span < 1e-6:
        return 0.0
    mid_y = (left_shoulder.y + right_shoulder.y) / 2.0
    return abs(nose.y - mid_y) / span


