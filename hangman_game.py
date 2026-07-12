from __future__ import annotations

import random
from dataclasses import dataclass
from dataclasses import field

from config import MAX_ERRORS
from config import WORDS_BY_DIFFICULTY


@dataclass
class HangmanGame:
    difficulty: str
    max_errors: int = MAX_ERRORS

    word: str = field(init=False)
    correct_letters: set[str] = field(
        default_factory=set,
        init=False,
    )
    wrong_letters: set[str] = field(
        default_factory=set,
        init=False,
    )

    def __post_init__(self) -> None:
        if self.difficulty not in WORDS_BY_DIFFICULTY:
            raise ValueError(
                f"Dificultad inválida: {self.difficulty}"
            )
        self.restart()

    def restart(self) -> None:
        """
        Selecciona una nueva palabra y limpia las letras utilizadas.
        """
        self.word = random.choice(
            WORDS_BY_DIFFICULTY[self.difficulty]
        )
        self.correct_letters.clear()
        self.wrong_letters.clear()

    @property
    def errors(self) -> int:
        return len(self.wrong_letters)

    @property
    def won(self) -> bool:
        return all(
            letter in self.correct_letters
            for letter in self.word
        )

    @property
    def lost(self) -> bool:
        return self.errors >= self.max_errors

    @property
    def finished(self) -> bool:
        return self.won or self.lost

    def masked_word(self) -> str:
        """
        Devuelve la palabra reemplazando las letras no adivinadas
        por guiones bajos.
        """
        return " ".join(
            letter if letter in self.correct_letters else "_"
            for letter in self.word
        )

    def guess(
        self,
        letter: str | None,
    ) -> str:
        """
        Registra una letra y devuelve el resultado.
        Posibles resultados: correct, wrong, repeated, invalid
        o finished.
        """
        if self.finished:
            return "finished"

        if not letter or len(letter) != 1:
            return "invalid"

        letter = letter.upper()

        if (
            letter in self.correct_letters
            or letter in self.wrong_letters
        ):
            return "repeated"

        if letter in self.word:
            self.correct_letters.add(letter)
            return "correct"

        self.wrong_letters.add(letter)
        return "wrong"