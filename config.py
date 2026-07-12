from __future__ import annotations

# ---------------------------------------------------------
# CONFIGURACIÓN DE LA VENTANA DE PYGAME
# ---------------------------------------------------------
SCREEN_WIDTH = 1360
SCREEN_HEIGHT = 760
FPS = 30

# ---------------------------------------------------------
# CONFIGURACIÓN DE LA CÁMARA
# ---------------------------------------------------------
# 0 representa la cámara principal.
# Si no funciona, puede cambiarse por 1.
CAMERA_INDEX = 0
CAMERA_CAPTURE_WIDTH = 960
CAMERA_CAPTURE_HEIGHT = 540

# Tamaño con el que se mostrará la cámara dentro de Pygame.
CAMERA_VIEW_WIDTH = 790
CAMERA_VIEW_HEIGHT = 445

# ---------------------------------------------------------
# CONFIGURACIÓN DEL JUEGO
# ---------------------------------------------------------
MAX_ERRORS = 9

# Tiempo durante el cual debe mantenerse una seña.
STABILITY_SECONDS = 0.75

# Letras que posee el clasificador inicial.
SUPPORTED_LETTERS = "ABCDEFGHILNPRST"

# Palabras utilizadas según la dificultad.
WORDS_BY_DIFFICULTY = {
    "Fácil": [
        "PINE",
        "PAL",
        "LINE",
        "RAT",
        "HAT",
        "TREE",
        "PEN",
    ],
    "Medio": [
        "PLANET",
        "LIGHT",
        "BANNER",
        "HEATER",
        "REPEAT",
        "LANTERN",
    ],
    "Difícil": [
        "PAINTER",
        "PLANTER",
        "BRIGHTEN",
        "PRINTER",
        "NARRATE",
    ],
}

# ---------------------------------------------------------
# CONEXIONES DE LOS 21 LANDMARKS DE LA MANO
# ---------------------------------------------------------
HAND_CONNECTIONS = (
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
)

# ---------------------------------------------------------
# PALETA DE COLORES
# ---------------------------------------------------------
BACKGROUND = (18, 24, 38)
PANEL = (28, 37, 57)
PANEL_ALT = (35, 46, 69)
WHITE = (244, 247, 252)
BLACK = (10, 13, 20)
GREY = (91, 103, 123)
MUTED = (170, 181, 199)
PRIMARY = (67, 184, 255)
SECONDARY = (126, 231, 135)
WARNING = (255, 196, 87)
DANGER = (255, 104, 104)