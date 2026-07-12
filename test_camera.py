import cv2


def main():
    # El valor 0 representa la cámara principal del equipo.
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not camera.isOpened():
        print("ERROR: No se pudo abrir la cámara.")
        print("Cierra Zoom, Meet, Discord o la aplicación Cámara.")
        print("También puedes cambiar el índice 0 por 1.")
        return

    # Resolución solicitada a la cámara.
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("Cámara iniciada correctamente.")
    print("Presiona Q o ESC para salir.")

    while True:
        success, frame = camera.read()

        if not success:
            print("ERROR: No se pudo leer el fotograma.")
            break

        # Reflejar la imagen para verla como un espejo.
        frame = cv2.flip(frame, 1)

        cv2.putText(
            frame,
            "PRUEBA DE CAMARA - Q O ESC PARA SALIR",
            (25, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

        cv2.imshow("Prueba de camara", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == 27:
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()