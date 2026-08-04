from collections.abc import Generator, Iterator
from decimal import Decimal
from typing import LiteralString

from gcode_py.code_block.command_type import CommandType
from gcode_py.code_block.point import Point
from gcode_py.code_block.word import Word
from gcode_py.code_block.word_type import WordType


class CodeBlock:
    """represents the line of code"""

    _raw_line: LiteralString | str
    _words: tuple[Word, ...]
    _original_line_number: int | None

    def __init__(self, *args: Word) -> None:
        self._set_words(args)

    def __repr__(self) -> str:
        return f"<CodeBlock {self._words}>"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CodeBlock):
            return NotImplemented
        return self._words == other._words

    def __str__(self) -> str:
        """String representation without line number"""

        def build_string() -> Generator[str]:
            for word in self._words:
                if word.word_type == WordType.COMMENT:
                    yield f"; {word.value}"
                else:
                    yield f"{word.word_type.value}{word.value} "

        return "".join(build_string()).strip()

    def __getitem__(self, index: int) -> Word:
        return self._words[index]

    def __len__(self) -> int:
        return len(self._words)

    def __iter__(self) -> Iterator[Word]:
        return iter(self._words)

    def _split_comment(self, line: LiteralString | str) -> tuple[str, str | None]:
        """Splits a line of G-code into the code part and the comment part."""
        code, separator, comment = line.partition(";")

        return (
            code.strip(),
            comment.strip() if separator else None,
        )

    def _set_words(self, words: tuple[Word, ...]) -> None:
        """Separate line number from instruction words."""
        self._original_line_number = None
        instruction_words: list[Word] = []
        for word in words:
            if word.word_type == WordType.LINE_NUMBER:
                self._original_line_number = int(word.value)
            else:
                instruction_words.append(word)
        self._words = tuple(instruction_words)

    def _parse(self, line: LiteralString | str) -> None:
        code, comment = self._split_comment(line)
        words = code.split()

        all_words = tuple(Word.from_string(word) for word in words)
        if comment:
            all_words = all_words + (Word(WordType.COMMENT, comment),)

        self._set_words(all_words)

    @classmethod
    def from_string(cls, line: LiteralString | str) -> CodeBlock:
        code_block = cls()
        code_block._raw_line = line
        code_block._parse(line)
        return code_block

    @property
    def position(self) -> Point | None:
        """Returns the position of the G-code line, if any."""
        x: Decimal | None = None
        y: Decimal | None = None
        z: Decimal | None = None
        for word in self._words:
            if word.word_type == WordType.X:
                x = Decimal(str(word.value))
            elif word.word_type == WordType.Y:
                y = Decimal(str(word.value))
            elif word.word_type == WordType.Z:
                z = Decimal(str(word.value))

        if x is not None or y is not None or z is not None:
            return Point(x=x, y=y, z=z)
        return None

    @property
    def is_movement(self) -> bool:
        """Returns True if the G-code line is a movement command (G0, G1, etc.)."""
        return any(word.word_type == CommandType.G for word in self._words)

    @property
    def is_setting(self) -> bool:
        """Returns True if the G-code line is a setting command (M3, M5, etc.)."""
        return any(word.word_type == CommandType.M for word in self._words)

    @property
    def string_comment(self) -> str | None:
        """Returns the comment part of the G-code line, if any."""
        for word in self._words:
            if word.word_type == WordType.COMMENT:
                return str(word.value)
        return None

    @property
    def line_number(self) -> int | None:
        """Returns the original line number of the G-code line, if any.

        Deprecated: Use original_line_number instead.
        """
        return self._original_line_number

    @property
    def original_line_number(self) -> int | None:
        """Returns the original line number from when the block was parsed."""
        return self._original_line_number

    @property
    def instruction(self) -> tuple[Word, ...]:
        """Returns the instruction words (excluding line number)."""
        return self._words

    @property
    def feed_rate(self) -> Decimal | None:
        """Returns the feed rate of the G-code line, if any."""
        for word in self._words:
            if word.word_type == WordType.F:
                return Decimal(word.value)
        return None

    @property
    def spindle_speed(self) -> Decimal | None:
        """Returns the spindle speed of the G-code line, if any."""
        for word in self._words:
            if word.word_type == WordType.S:
                return Decimal(word.value)
        return None
