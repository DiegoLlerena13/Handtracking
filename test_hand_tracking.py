import cv2

from config import CAMERA_INDEX
from hand_tracker import HandTracker


def main():
    camera = cv2.VideoCapture(
        CAMERA_INDEX,
        cv2.CAP_DSHOW,
    )

    if not camera.isOpened():
        camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        print("ERROR: No fue posible abrir la cámara.")
        return

    tracker = HandTracker()

    print("Hand Tracking iniciado.")
    print("Presiona Q o ESC para cerrar.")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("No se pudo leer el fotograma.")
                break

            # Reflejo horizontal tipo espejo.
            frame = cv2.flip(frame, 1)

            result = tracker.process(frame)

            raw_text = result.raw_letter or "-"
            stable_text = result.stable_letter or "-"

            cv2.putText(
                result.frame,
                f"Detectada: {raw_text}",
                (25, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

            cv2.putText(
                result.frame,
                f"Estable: {stable_text}",
                (25, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 120),
                2,
                cv2.LINE_AA,
            )

            # Barra de estabilidad.
            bar_x = 25
            bar_y = 110
            bar_width = 300
            bar_height = 20

            cv2.rectangle(
                result.frame,
                (bar_x, bar_y),
                (bar_x + bar_width, bar_y + bar_height),
                (100, 100, 100),
                2,
            )

            progress_width = int(
                bar_width * result.stability_progress
            )

            cv2.rectangle(
                result.frame,
                (bar_x, bar_y),
                (
                    bar_x + progress_width,
                    bar_y + bar_height,
                ),
                (0, 220, 100),
                -1,
            )

            cv2.imshow(
                "Prueba de Hand Tracking",
                result.frame,
            )

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                break
    finally:
        tracker.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()