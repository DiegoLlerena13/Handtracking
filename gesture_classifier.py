from __future__ import annotations

from dataclasses import dataclass
from math import hypot
from typing import Sequence


@dataclass(frozen=True)
class SimpleLandmark:
    x: float
    y: float
    z: float = 0.0


def distance(
    point_a: SimpleLandmark,
    point_b: SimpleLandmark,
) -> float:
    """
    Calcula la distancia euclidiana entre dos landmarks.
    """
    return hypot(
        point_a.x - point_b.x,
        point_a.y - point_b.y,
    )


def finger_up(
    points: Sequence[SimpleLandmark],
    tip: int,
    pip: int,
    margin: float = 0.018,
) -> bool:
    """
    Comprueba si la punta de un dedo se encuentra por encima
    de su articulación PIP.
    """
    return points[tip].y < points[pip].y - margin


def finger_down(
    points: Sequence[SimpleLandmark],
    tip: int,
    pip: int,
    margin: float = 0.012,
) -> bool:
    """
    Comprueba si la punta se encuentra debajo de la articulación PIP.
    """
    return points[tip].y > points[pip].y + margin


def horizontal(
    points: Sequence[SimpleLandmark],
    tip: int,
    pip: int,
    tolerance: float = 0.045,
) -> bool:
    """
    Comprueba si un dedo se encuentra aproximadamente
    en posición horizontal.
    """
    return abs(points[tip].y - points[pip].y) < tolerance


def canonicalize(
    points,
    handedness: str,
) -> list[SimpleLandmark]:
    """
    Refleja las coordenadas de la mano izquierda para analizar
    ambas manos con reglas equivalentes.
    """
    mirror = handedness.lower() == "left"
    return [
        SimpleLandmark(
            x=1.0 - point.x if mirror else point.x,
            y=point.y,
            z=getattr(point, "z", 0.0),
        )
        for point in points
    ]


class GestureClassifier:
    """
    Clasificador heurístico de configuraciones manuales.
    No corresponde todavía a un modelo entrenado.
    Las letras se reconocen mediante reglas geométricas.
    """

    def classify(
        self,
        landmarks,
        handedness: str = "Right",
    ) -> str | None:
        if landmarks is None or len(landmarks) != 21:
            return None

        points = canonicalize(landmarks, handedness)

        # Estado de los cuatro dedos principales.
        index_up = finger_up(points, 8, 6)
        middle_up = finger_up(points, 12, 10)
        ring_up = finger_up(points, 16, 14)
        pinky_up = finger_up(points, 20, 18)

        index_down = finger_down(points, 8, 6)
        middle_down = finger_down(points, 12, 10)
        ring_down = finger_down(points, 16, 14)
        pinky_down = finger_down(points, 20, 18)

        # Distancias importantes.
        thumb_index = distance(points[4], points[8])
        thumb_middle = distance(points[4], points[12])
        thumb_ring = distance(points[4], points[16])

        # -------------------------------------------------
        # LETRA F
        # Pulgar e índice juntos.
        # Medio, anular y meñique extendidos.
        # -------------------------------------------------
        if (
            thumb_index < 0.065
            and middle_up
            and ring_up
            and pinky_up
        ):
            return "F"

        # -------------------------------------------------
        # LETRA L
        # Índice vertical, pulgar horizontal
        # y los demás dedos cerrados.
        # -------------------------------------------------
        if (
            index_up
            and middle_down
            and ring_down
            and pinky_down
            and abs(points[4].x - points[3].x) > 0.045
            and abs(points[4].y - points[3].y) < 0.075
        ):
            return "L"

        # -------------------------------------------------
        # LETRA I
        # Solamente el meñique está extendido.
        # -------------------------------------------------
        if (
            index_down
            and middle_down
            and ring_down
            and pinky_up
        ):
            return "I"

        # -------------------------------------------------
        # LETRA D
        # Índice extendido y los otros dedos doblados.
        # -------------------------------------------------
        if (
            index_up
            and middle_down
            and ring_down
            and pinky_down
            and thumb_middle < 0.12
            and thumb_ring < 0.14
        ):
            return "D"

        # -------------------------------------------------
        # LETRA H
        # Índice y medio horizontales.
        # -------------------------------------------------
        if (
            horizontal(points, 8, 6)
            and horizontal(points, 12, 10)
            and abs(points[8].x - points[5].x) > 0.075
            and abs(points[12].x - points[9].x) > 0.075
            and ring_down
            and pinky_down
        ):
            return "H"

        # -------------------------------------------------
        # LETRA G
        # Índice horizontal y los demás dedos cerrados.
        # -------------------------------------------------
        if (
            horizontal(points, 8, 6)
            and abs(points[8].x - points[5].x) > 0.08
            and middle_down
            and ring_down
            and pinky_down
        ):
            return "G"

        # -------------------------------------------------
        # LETRA R
        # Índice y medio levantados y próximos.
        # -------------------------------------------------
        if (
            index_up
            and middle_up
            and ring_down
            and pinky_down
            and abs(points[8].x - points[12].x) > 0.018
            and distance(points[8], points[12]) < 0.13
        ):
            return "R"

        # -------------------------------------------------
        # LETRA P
        # Índice extendido, otros dedos cerrados
        # y pulgar próximo al anular.
        # -------------------------------------------------
        if (
            index_up
            and middle_down
            and ring_down
            and pinky_down
            and points[4].y > points[9].y
            and abs(points[4].x - points[16].x) < 0.14
        ):
            return "P"

        # -------------------------------------------------
        # LETRA B
        # Cuatro dedos extendidos y pulgar recogido.
        # -------------------------------------------------
        if (
            index_up
            and middle_up
            and ring_up
            and pinky_up
            and points[4].y > points[3].y
        ):
            return "B"

        # -------------------------------------------------
        # LETRA E
        # Todos los dedos flexionados.
        # -------------------------------------------------
        if (
            index_down
            and middle_down
            and ring_down
            and pinky_down
            and points[4].y > min(
                points[8].y,
                points[12].y,
                points[16].y,
                points[20].y,
            )
        ):
            return "E"

        # -------------------------------------------------
        # LETRA S
        # Puño cerrado con pulgar separado horizontalmente.
        # -------------------------------------------------
        if (
            index_down
            and middle_down
            and ring_down
            and pinky_down
            and abs(points[4].x - points[3].x) > 0.065
        ):
            return "S"

        # -------------------------------------------------
        # LETRA A
        # Puño cerrado con pulgar vertical.
        # -------------------------------------------------
        if (
            index_down
            and middle_down
            and ring_down
            and pinky_down
            and points[4].y < points[3].y
            and abs(points[4].x - points[3].x) <= 0.065
        ):
            return "A"

        # -------------------------------------------------
        # LETRA C
        # Separación curva entre pulgar e índice.
        # -------------------------------------------------
        if (
            0.10 < thumb_index < 0.38
            and not (
                index_up
                and middle_up
                and ring_up
                and pinky_up
            )
            and abs(points[8].y - points[4].y) < 0.30
        ):
            return "C"

        # -------------------------------------------------
        # LETRA N
        # Regla heredada del prototipo anterior.
        # -------------------------------------------------
        if (
            points[8].y > points[7].y
            and points[12].y > points[11].y
            and points[16].y < points[14].y
            and points[20].y < points[18].y
            and points[4].x < points[3].x
        ):
            return "N"

        # -------------------------------------------------
        # LETRA T
        # Mano abierta y dedos aproximadamente alineados.
        # -------------------------------------------------
        if (
            index_up
            and middle_up
            and ring_up
            and pinky_up
            and points[4].y < points[3].y
            and abs(points[8].x - points[12].x) < 0.085
            and abs(points[12].x - points[16].x) < 0.085
            and abs(points[16].x - points[20].x) < 0.085
        ):
            return "T"

        return None