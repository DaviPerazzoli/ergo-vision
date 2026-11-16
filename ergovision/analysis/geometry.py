import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: float
    y: float


def neck_angle_deg(ear: Point, shoulder_mid: Point) -> float:
    """Ângulo absoluto entre o eixo orelha–ombro e a vertical da imagem.

    Coordenadas com y crescendo para baixo. 0° é a orelha exatamente acima
    do meio dos ombros.
    """
    dx = ear.x - shoulder_mid.x
    dy = ear.y - shoulder_mid.y
    if dx == 0 and dy == 0:
        return 0.0
    return abs(math.degrees(math.atan2(dx, -dy)))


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
