from __future__ import annotations

import pygame

from config import BACKGROUND
from config import BLACK
from config import DANGER
from config import GREY
from config import MUTED
from config import PANEL
from config import PANEL_ALT
from config import PRIMARY
from config import SECONDARY
from config import SUPPORTED_LETTERS
from config import WARNING
from config import WHITE


class Fonts:
    def __init__(self) -> None:
        self.title = pygame.font.SysFont(
            "segoeui", 46, bold=True,
        )
        self.h1 = pygame.font.SysFont(
            "segoeui", 32, bold=True,
        )
        self.h2 = pygame.font.SysFont(
            "segoeui", 24, bold=True,
        )
        self.body = pygame.font.SysFont(
            "segoeui", 20,
        )
        self.small = pygame.font.SysFont(
            "segoeui", 16,
        )
        self.word = pygame.font.SysFont(
            "consolas", 40, bold=True,
        )
        self.letter = pygame.font.SysFont(
            "segoeui", 68, bold=True,
        )


def draw_text(
    surface,
    text,
    font,
    color,
    position,
    center=False,
):
    image = font.render(
        str(text),
        True,
        color,
    )
    rectangle = image.get_rect()

    if center:
        rectangle.center = position
    else:
        rectangle.topleft = position

    surface.blit(image, rectangle)
    return rectangle


def rounded_panel(
    surface,
    rectangle,
    color=PANEL,
    radius=18,
    border_color=None,
):
    pygame.draw.rect(
        surface,
        color,
        rectangle,
        border_radius=radius,
    )
    if border_color:
        pygame.draw.rect(
            surface,
            border_color,
            rectangle,
            2,
            border_radius=radius,
        )


class Button:
    def __init__(
        self,
        rectangle,
        text,
        color=PRIMARY,
        enabled=True,
    ):
        self.rect = pygame.Rect(rectangle)
        self.text = text
        self.color = color
        self.enabled = enabled

    def draw(
        self,
        surface,
        font,
        mouse_position,
    ):
        color = self.color if self.enabled else GREY

        if (
            self.enabled
            and self.rect.collidepoint(mouse_position)
        ):
            color = tuple(
                min(channel + 22, 255) for channel in color
            )

        pygame.draw.rect(
            surface,
            color,
            self.rect,
            border_radius=12,
        )

        draw_text(
            surface,
            self.text,
            font,
            BLACK if self.enabled else MUTED,
            self.rect.center,
            center=True,
        )

    def clicked(self, event) -> bool:
        return (
            self.enabled
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


def draw_hangman(
    surface,
    errors,
    origin=(930, 275),
):
    x, y = origin
    active_color = WHITE
    inactive_color = (72, 84, 105)
    line_width = 6

    stages = [
        lambda color: pygame.draw.line(
            surface, color,
            (x, y + 265), (x + 250, y + 265),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 40, y + 265), (x + 40, y),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 40, y), (x + 200, y),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 200, y), (x + 200, y + 38),
            line_width,
        ),
        lambda color: pygame.draw.circle(
            surface, color,
            (x + 200, y + 77), 39,
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 200, y + 116), (x + 200, y + 192),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 200, y + 132), (x + 158, y + 165),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 200, y + 132), (x + 242, y + 165),
            line_width,
        ),
        lambda color: pygame.draw.line(
            surface, color,
            (x + 200, y + 192), (x + 165, y + 240),
            line_width,
        ),
    ]

    for index, stage in enumerate(
        stages, start=1,
    ):
        color = (
            active_color if errors >= index else inactive_color
        )
        stage(color)


def draw_letter_guide(
    surface,
    fonts,
    correct_letters,
    wrong_letters,
    top=625,
):
    draw_text(
        surface,
        "Letras configuradas",
        fonts.h2,
        WHITE,
        (35, top - 40),
    )

    start_x = 35
    cell_width = 70
    cell_height = 54
    gap = 10

    for index, letter in enumerate(
        SUPPORTED_LETTERS
    ):
        row = index // 8
        column = index % 8

        rectangle = pygame.Rect(
            start_x + column * (cell_width + gap),
            top + row * (cell_height + gap),
            cell_width,
            cell_height,
        )

        color = PANEL_ALT
        if letter in correct_letters:
            color = SECONDARY
        elif letter in wrong_letters:
            color = DANGER

        rounded_panel(
            surface,
            rectangle,
            color,
            10,
        )

        draw_text(
            surface,
            letter,
            fonts.h2,
            BLACK if color != PANEL_ALT else WHITE,
            rectangle.center,
            center=True,
        )


def draw_menu(
    surface,
    fonts,
    buttons,
    mouse_position,
):
    surface.fill(BACKGROUND)

    draw_text(
        surface,
        "AHORCADO CON RECONOCIMIENTO DE SEÑAS",
        fonts.title,
        WHITE,
        (680, 105),
        center=True,
    )

    draw_text(
        surface,
        "Python + Pygame + OpenCV + MediaPipe",
        fonts.h2,
        MUTED,
        (680, 160),
        center=True,
    )

    information_panel = pygame.Rect(
        220, 215, 920, 120,
    )
    rounded_panel(
        surface,
        information_panel,
        PANEL,
        18,
    )

    draw_text(
        surface,
        "Selecciona una dificultad y realiza las señas frente a la cámara.",
        fonts.body,
        WHITE,
        (680, 255),
        center=True,
    )

    draw_text(
        surface,
        "Mantén la letra y luego pulsa PROBAR o la barra espaciadora.",
        fonts.body,
        WHITE,
        (680, 288),
        center=True,
    )

    for button in buttons:
        button.draw(
            surface,
            fonts.h2,
            mouse_position,
        )

    draw_text(
        surface,
        "También puedes utilizar las teclas 1, 2 y 3",
        fonts.small,
        MUTED,
        (680, 535),
        center=True,
    )

    draw_text(
        surface,
        "ESC: salir",
        fonts.small,
        MUTED,
        (680, 700),
        center=True,
    )