from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import cv2
import pygame

from config import BACKGROUND
from config import CAMERA_CAPTURE_HEIGHT
from config import CAMERA_CAPTURE_WIDTH
from config import CAMERA_INDEX
from config import CAMERA_VIEW_HEIGHT
from config import CAMERA_VIEW_WIDTH
from config import DANGER
from config import FPS
from config import MUTED
from config import PANEL
from config import PRIMARY
from config import SCREEN_HEIGHT
from config import SCREEN_WIDTH
from config import SECONDARY
from config import WARNING
from config import WHITE
from hand_tracker import HandTracker
from hangman_game import HangmanGame
from ui import Button
from ui import Fonts
from ui import draw_hangman
from ui import draw_letter_guide
from ui import draw_menu
from ui import draw_text
from ui import rounded_panel


def open_camera():
    """
    Abre la cámara definida en config.py.
    """
    camera = cv2.VideoCapture(
        CAMERA_INDEX,
        cv2.CAP_DSHOW,
    )

    if not camera.isOpened():
        camera = cv2.VideoCapture(CAMERA_INDEX)

    camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        CAMERA_CAPTURE_WIDTH,
    )
    camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        CAMERA_CAPTURE_HEIGHT,
    )

    return camera


def frame_to_surface(
    frame,
    size,
):
    """
    Convierte una imagen de OpenCV a una superficie
    compatible con Pygame.
    """
    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB,
    )
    image_height, image_width = rgb_frame.shape[:2]

    surface = pygame.image.frombuffer(
        rgb_frame.tobytes(),
        (image_width, image_height),
        "RGB",
    )

    return pygame.transform.smoothscale(
        surface,
        size,
    )


def save_screenshot(screen):
    """
    Guarda una captura de la ventana de Pygame.
    """
    folder = Path("capturas")
    folder.mkdir(exist_ok=True)

    filename = folder / (
        f"captura_"
        f"{datetime.now():%Y%m%d_%H%M%S}.png"
    )

    pygame.image.save(
        screen,
        str(filename),
    )

    return filename


def draw_game_screen(
    screen,
    fonts,
    game,
    camera_surface,
    raw_letter,
    stable_letter,
    progress,
    status,
    buttons,
    mouse_position,
):
    screen.fill(BACKGROUND)

    draw_text(
        screen,
        f"Nivel: {game.difficulty}",
        fonts.h2,
        WHITE,
        (35, 22),
    )

    draw_text(
        screen,
        "C: captura   M: menú   N: nueva palabra   ESC: salir",
        fonts.small,
        MUTED,
        (640, 30),
        center=True,
    )

    # -----------------------------------------------------
    # PANEL DE LA CÁMARA
    # -----------------------------------------------------
    camera_rectangle = pygame.Rect(
        30, 65,
        CAMERA_VIEW_WIDTH,
        CAMERA_VIEW_HEIGHT,
    )
    rounded_panel(
        screen,
        camera_rectangle,
        PANEL,
        18,
    )

    if camera_surface:
        screen.blit(
            camera_surface,
            camera_rectangle,
        )
    else:
        draw_text(
            screen,
            "No se pudo leer la cámara",
            fonts.h1,
            DANGER,
            camera_rectangle.center,
            center=True,
        )

    # Letra detectada instantáneamente.
    pygame.draw.rect(
        screen,
        (12, 18, 28),
        (45, 80, 280, 50),
        border_radius=12,
    )
    draw_text(
        screen,
        f"Detección: {raw_letter or '-'}",
        fonts.h2,
        WHITE,
        (60, 91),
    )

    # -----------------------------------------------------
    # BARRA DE ESTABILIDAD
    # -----------------------------------------------------
    stability_bar = pygame.Rect(
        45, 470, 745, 18,
    )
    pygame.draw.rect(
        screen,
        (74, 83, 101),
        stability_bar,
        border_radius=9,
    )

    progress_width = int(
        stability_bar.width * max(0.0, min(progress, 1.0))
    )
    progress_rectangle = pygame.Rect(
        stability_bar.x,
        stability_bar.y,
        progress_width,
        stability_bar.height,
    )
    pygame.draw.rect(
        screen,
        SECONDARY,
        progress_rectangle,
        border_radius=9,
    )

    draw_text(
        screen,
        "Mantén la seña estable hasta completar la barra",
        fonts.small,
        WHITE,
        (45, 495),
    )

    # -----------------------------------------------------
    # PANEL DEL JUEGO
    # -----------------------------------------------------
    game_panel = pygame.Rect(
        840, 65, 490, 500,
    )
    rounded_panel(
        screen,
        game_panel,
        PANEL,
        18,
    )

    draw_text(
        screen,
        "PALABRA",
        fonts.h2,
        MUTED,
        (875, 90),
    )

    draw_text(
        screen,
        game.masked_word(),
        fonts.word,
        WHITE,
        (1085, 145),
        center=True,
    )

    draw_text(
        screen,
        f"Errores: {game.errors}/{game.max_errors}",
        fonts.body,
        WARNING,
        (875, 190),
    )

    wrong_text = (
        " ".join(sorted(game.wrong_letters)) or "—"
    )
    draw_text(
        screen,
        f"Incorrectas: {wrong_text}",
        fonts.body,
        WHITE,
        (875, 223),
    )

    draw_hangman(
        screen,
        game.errors,
        origin=(930, 275),
    )

    # -----------------------------------------------------
    # LETRA ESTABLE
    # -----------------------------------------------------
    stable_panel = pygame.Rect(
        650, 520, 170, 90,
    )
    rounded_panel(
        screen,
        stable_panel,
        (36, 52, 72),
        16,
        PRIMARY,
    )

    draw_text(
        screen,
        "LETRA LISTA",
        fonts.small,
        MUTED,
        (735, 538),
        center=True,
    )

    draw_text(
        screen,
        stable_letter or "—",
        fonts.letter,
        SECONDARY if stable_letter else MUTED,
        (735, 582),
        center=True,
    )

    for button in buttons:
        if button.text == "PROBAR":
            button.enabled = not game.finished
        button.draw(
            screen,
            fonts.h2,
            mouse_position,
        )

    # -----------------------------------------------------
    # MENSAJE DE ESTADO
    # -----------------------------------------------------
    status_color = WHITE
    if (
        "correcta" in status.lower()
        or "ganaste" in status.lower()
    ):
        status_color = SECONDARY
    elif (
        "incorrecta" in status.lower()
        or "perdiste" in status.lower()
    ):
        status_color = DANGER
    elif (
        "repetida" in status.lower()
        or "mantén" in status.lower()
    ):
        status_color = WARNING

    draw_text(
        screen,
        status,
        fonts.body,
        status_color,
        (35, 545),
    )

    draw_letter_guide(
        screen,
        fonts,
        game.correct_letters,
        game.wrong_letters,
        top=625,
    )

    # -----------------------------------------------------
    # MENSAJE FINAL
    # -----------------------------------------------------
    if game.finished:
        overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.SRCALPHA,
        )
        overlay.fill((5, 8, 15, 175))
        screen.blit(overlay, (0, 0))

        result_box = pygame.Rect(
            350, 230, 660, 250,
        )
        rounded_panel(
            screen,
            result_box,
            PANEL,
            22,
            PRIMARY,
        )

        title = (
            "¡GANASTE!" if game.won else "PERDISTE"
        )
        title_color = (
            SECONDARY if game.won else DANGER
        )

        draw_text(
            screen,
            title,
            fonts.title,
            title_color,
            (680, 290),
            center=True,
        )

        draw_text(
            screen,
            f"La palabra era: {game.word}",
            fonts.h1,
            WHITE,
            (680, 355),
            center=True,
        )

        draw_text(
            screen,
            "Presiona N para jugar otra vez o M para volver al menú",
            fonts.body,
            MUTED,
            (680, 420),
            center=True,
        )


def run_game(
    screen,
    clock,
    fonts,
    difficulty,
):
    game = HangmanGame(difficulty)
    camera = open_camera()
    tracker = HandTracker()

    test_button = Button(
        (845, 585, 210, 62),
        "PROBAR",
        SECONDARY,
    )
    new_button = Button(
        (1070, 585, 125, 62),
        "NUEVA",
        PRIMARY,
    )
    menu_button = Button(
        (1210, 585, 120, 62),
        "MENÚ",
        WARNING,
    )
    buttons = [
        test_button,
        new_button,
        menu_button,
    ]

    status = "Coloca una mano frente a la cámara"
    raw_letter = None
    stable_letter = None
    progress = 0.0
    camera_surface = None

    try:
        while True:
            mouse_position = pygame.mouse.get_pos()

            if camera.isOpened():
                success, frame = camera.read()
            else:
                success, frame = False, None

            if success:
                frame = cv2.flip(frame, 1)
                tracking = tracker.process(frame)

                raw_letter = tracking.raw_letter
                stable_letter = tracking.stable_letter
                progress = tracking.stability_progress

                camera_surface = frame_to_surface(
                    tracking.frame,
                    (
                        CAMERA_VIEW_WIDTH,
                        CAMERA_VIEW_HEIGHT,
                    ),
                )

                if raw_letter and not stable_letter:
                    status = (
                        f"Mantén la seña "
                        f"{raw_letter} estable"
                    )
                elif stable_letter:
                    status = (
                        f"Letra {stable_letter} lista: "
                        f"pulsa PROBAR"
                    )
                else:
                    status = (
                        "No hay una seña reconocida"
                    )
            else:
                status = (
                    "No se pudo acceder a la cámara. "
                    "Revisa el índice y los permisos."
                )

            submit_requested = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "quit"

                    if event.key == pygame.K_m:
                        return "menu"

                    if event.key == pygame.K_n:
                        game.restart()
                        tracker.filter.reset()
                        status = "Nueva palabra iniciada"

                    if event.key == pygame.K_SPACE:
                        submit_requested = True

                    if event.key == pygame.K_c:
                        image_path = save_screenshot(
                            screen
                        )
                        status = (
                            f"Captura guardada: "
                            f"{image_path.name}"
                        )

                if test_button.clicked(event):
                    submit_requested = True

                if new_button.clicked(event):
                    game.restart()
                    tracker.filter.reset()
                    status = "Nueva palabra iniciada"

                if menu_button.clicked(event):
                    return "menu"

            if submit_requested:
                result = game.guess(stable_letter)

                messages = {
                    "correct": (
                        f"Letra {stable_letter}: correcta"
                    ),
                    "wrong": (
                        f"Letra {stable_letter}: incorrecta"
                    ),
                    "repeated": (
                        f"Letra {stable_letter}: repetida. "
                        f"No se descuenta otro intento"
                    ),
                    "invalid": (
                        "Mantén primero una seña "
                        "hasta completar la barra"
                    ),
                    "finished": (
                        "La partida ya terminó"
                    ),
                }

                status = messages[result]
                tracker.filter.reset()
                stable_letter = None
                progress = 0.0

                if game.won:
                    status = "¡Ganaste!"
                elif game.lost:
                    status = "Perdiste"

            draw_game_screen(
                screen=screen,
                fonts=fonts,
                game=game,
                camera_surface=camera_surface,
                raw_letter=raw_letter,
                stable_letter=stable_letter,
                progress=progress,
                status=status,
                buttons=buttons,
                mouse_position=mouse_position,
            )

            pygame.display.flip()
            clock.tick(FPS)
    finally:
        tracker.close()
        camera.release()


def main():
    pygame.init()
    pygame.display.set_caption(
        "Ahorcado con reconocimiento de señas"
    )

    screen = pygame.display.set_mode(
        (
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
        )
    )
    clock = pygame.time.Clock()
    fonts = Fonts()

    menu_buttons = [
        Button(
            (320, 400, 220, 82),
            "Fácil",
            SECONDARY,
        ),
        Button(
            (570, 400, 220, 82),
            "Medio",
            PRIMARY,
        ),
        Button(
            (820, 400, 220, 82),
            "Difícil",
            WARNING,
        ),
    ]

    while True:
        mouse_position = pygame.mouse.get_pos()

        draw_menu(
            screen,
            fonts,
            menu_buttons,
            mouse_position,
        )
        pygame.display.flip()

        selected_difficulty = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if event.key == pygame.K_1:
                    selected_difficulty = "Fácil"
                elif event.key == pygame.K_2:
                    selected_difficulty = "Medio"
                elif event.key == pygame.K_3:
                    selected_difficulty = "Difícil"

            difficulties = (
                "Fácil",
                "Medio",
                "Difícil",
            )
            for button, difficulty in zip(
                menu_buttons, difficulties,
            ):
                if button.clicked(event):
                    selected_difficulty = difficulty

        if selected_difficulty:
            result = run_game(
                screen,
                clock,
                fonts,
                selected_difficulty,
            )
            if result == "quit":
                pygame.quit()
                sys.exit()

        clock.tick(FPS)


if __name__ == "__main__":
    main()