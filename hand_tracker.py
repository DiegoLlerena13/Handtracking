from __future__ import annotations

import time
from dataclasses import dataclass

import cv2
import mediapipe as mp

from config import HAND_CONNECTIONS
from config import STABILITY_SECONDS
from gesture_classifier import GestureClassifier


@dataclass
class TrackingOutput:
    frame: object
    raw_letter: str | None
    stable_letter: str | None
    stability_progress: float
    landmarks: list | None
    handedness: str


class StableLetterFilter:
    """
    Evita aceptar letras que aparezcan solamente durante
    uno o pocos fotogramas.
    """

    def __init__(
        self,
        required_seconds: float = STABILITY_SECONDS,
    ) -> None:
        self.required_seconds = required_seconds
        self.candidate: str | None = None
        self.candidate_since = 0.0
        self.stable_letter: str | None = None

    def reset(self) -> None:
        self.candidate = None
        self.candidate_since = 0.0
        self.stable_letter = None

    def update(
        self,
        letter: str | None,
        current_time: float,
    ) -> tuple[str | None, float]:
        if letter is None:
            self.reset()
            return None, 0.0

        if letter != self.candidate:
            self.candidate = letter
            self.candidate_since = current_time
            self.stable_letter = None
            return None, 0.0

        elapsed = current_time - self.candidate_since
        progress = min(
            elapsed / self.required_seconds,
            1.0,
        )

        if elapsed >= self.required_seconds:
            self.stable_letter = letter

        return self.stable_letter, progress


class HandTracker:
    def __init__(self) -> None:
        self.classifier = GestureClassifier()
        self.filter = StableLetterFilter()

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            model_complexity=1,
            max_num_hands=1,
            min_detection_confidence=0.70,
            min_tracking_confidence=0.70,
        )

    def close(self) -> None:
        self.hands.close()

    @staticmethod
    def draw_landmarks(
        frame,
        hand_landmarks,
    ) -> None:
        image_height, image_width = frame.shape[:2]

        points = [
            (
                int(landmark.x * image_width),
                int(landmark.y * image_height),
            )
            for landmark in hand_landmarks.landmark
        ]

        # Dibujar las conexiones entre articulaciones.
        for start, end in HAND_CONNECTIONS:
            cv2.line(
                frame,
                points[start],
                points[end],
                (92, 230, 135),
                3,
                cv2.LINE_AA,
            )

        # Dibujar los 21 puntos.
        for point in points:
            cv2.circle(
                frame,
                point,
                5,
                (55, 120, 255),
                -1,
                cv2.LINE_AA,
            )
            cv2.circle(
                frame,
                point,
                8,
                (245, 247, 252),
                2,
                cv2.LINE_AA,
            )

        # Calcular el rectángulo que contiene la mano.
        x_values = [point[0] for point in points]
        y_values = [point[1] for point in points]

        padding = 20
        x1 = max(min(x_values) - padding, 0)
        y1 = max(min(y_values) - padding, 0)
        x2 = min(
            max(x_values) + padding,
            image_width - 1,
        )
        y2 = min(
            max(y_values) + padding,
            image_height - 1,
        )

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (80, 255, 140),
            2,
        )

    def process(self, frame) -> TrackingOutput:
        current_time = time.monotonic()

        # OpenCV captura en BGR y MediaPipe procesa RGB.
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB,
        )
        rgb_frame.flags.writeable = False
        results = self.hands.process(rgb_frame)
        rgb_frame.flags.writeable = True

        raw_letter = None
        stable_letter = None
        stability_progress = 0.0
        landmarks = None
        handedness = "Right"

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = list(
                hand_landmarks.landmark
            )

            if results.multi_handedness:
                handedness = (
                    results
                    .multi_handedness[0]
                    .classification[0]
                    .label
                )

            raw_letter = self.classifier.classify(
                landmarks,
                handedness,
            )

            stable_letter, stability_progress = (
                self.filter.update(
                    raw_letter,
                    current_time,
                )
            )

            self.draw_landmarks(
                frame,
                hand_landmarks,
            )
        else:
            self.filter.reset()

        return TrackingOutput(
            frame=frame,
            raw_letter=raw_letter,
            stable_letter=stable_letter,
            stability_progress=stability_progress,
            landmarks=landmarks,
            handedness=handedness,
        )