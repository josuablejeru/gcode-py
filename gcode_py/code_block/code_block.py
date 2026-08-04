from collections.abc import Generator, Iterator
from decimal import Decimal

from gcode_py.code_block.command_type import CommandType
from gcode_py.code_block.point import Point
from gcode_py.code_block.word import Word
from gcode_py.code_block.word_type import WordType


class CodeBlock:
    """Represents a line of code.

    Blocks are immutable, being tuples of immutable Words. That makes __hash__ sound:
    a mutable element would leave the cached tuple hash stale and lose the block in a
    dict. Use replace_word / insert_word / remove_word to derive a changed copy, and
    assign it back into the Program, which is the one mutable layer.
    """

    __slots__ = ("_original_line_number", "_original_line_number_text", "_words")

    _words: tuple[Word, ...]
    _original_line_number: int | None
    _original_line_number_text: str | None

    def __init__(self, *args: Word) -> None:
        """Separate the line number from the instruction words."""
        line_number: int | None = None
        line_number_text: str | None = None
        instruction_words: list[Word] = []
        for word in args:
            if word.word_type == WordType.LINE_NUMBER:
                line_number = int(word.value)
                line_number_text = word.formatted_value
            else:
                instruction_words.append(word)

        self._words = tuple(instruction_words)
        self._original_line_number = line_number
        self._original_line_number_text = line_number_text

    def replace_word(self, index: int, word: Word) -> CodeBlock:
        """Return a new block with the word at `index` swapped out."""
        words = list(self._words)
        words[index] = word
        return self._rebuild(words)

    def replace_value(self, word_type: WordType | CommandType, value: Decimal | str) -> CodeBlock:
        """Return a new block with the first word of `word_type` set to `value`.

        Raises ValueError if the block has no such word, so a typo cannot pass silently.
        """
        for index, word in enumerate(self._words):
            if word.word_type == word_type:
                return self.replace_word(index, word.replace(value=value))
        raise ValueError(f"No {word_type.value} word in block: {self}")

    def insert_word(self, index: int, word: Word) -> CodeBlock:
        """Return a new block with `word` inserted at `index`."""
        words = list(self._words)
        words.insert(index, word)
        return self._rebuild(words)

    def remove_word(self, index: int) -> CodeBlock:
        """Return a new block with the word at `index` removed."""
        words = list(self._words)
        del words[index]
        return self._rebuild(words)

    def _rebuild(self, words: list[Word]) -> CodeBlock:
        """Build a block from new instruction words, carrying the line number over.

        The line number lives outside _words, so reconstructing without it would
        silently drop it.
        """
        if self._original_line_number_text is None:
            return CodeBlock(*words)
        return CodeBlock(Word(WordType.LINE_NUMBER, self._original_line_number_text), *words)

    def __repr__(self) -> str:
        return f"<CodeBlock {self._words}>"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CodeBlock):
            return NotImplemented
        return self._words == other._words

    def __hash__(self) -> int:
        """Hash the instruction words only, matching __eq__ (line numbers excluded)."""
        return hash(self._words)

    def __str__(self) -> str:
        """String representation without line number"""

        def build_string() -> Generator[str]:
            for word in self._words:
                if word.word_type == WordType.COMMENT:
                    yield f"; {word.formatted_value}"
                elif word.word_type == WordType.PROGRAM_MARKER:
                    yield f"%{word.formatted_value} "
                else:
                    yield f"{word.word_type.value}{word.formatted_value} "

        return "".join(build_string()).strip()

    def __getitem__(self, index: int) -> Word:
        return self._words[index]

    def __len__(self) -> int:
        return len(self._words)

    def __iter__(self) -> Iterator[Word]:
        return iter(self._words)

    @staticmethod
    def _split_comment(line: str) -> tuple[str, str | None]:
        """Splits a line of G-code into the code part and the comment part."""
        code, separator, comment = line.partition(";")

        return (
            code.strip(),
            comment.strip() if separator else None,
        )

    @classmethod
    def from_string(cls, line: str) -> CodeBlock:
        """Parse a line of G-code. Words are built first, then the block around them."""
        code, comment = cls._split_comment(line)

        words = [Word.from_string(word) for word in code.split()]
        if comment:
            words.append(Word(WordType.COMMENT, comment))

        return cls(*words)

    @property
    def position(self) -> Point | None:
        """Return the position of the G-code line, if any."""
        x: Decimal | None = None
        y: Decimal | None = None
        z: Decimal | None = None

        for word in self._words:
            match word.word_type:
                case WordType.X:
                    x = Decimal(word.value)
                case WordType.Y:
                    y = Decimal(word.value)
                case WordType.Z:
                    z = Decimal(word.value)

        return Point(x=x, y=y, z=z) if any(value is not None for value in (x, y, z)) else None

    @property
    def is_movement(self) -> bool:
        """Returns True if the G-code line is a movement command (G0, G1, etc.)."""
        return any(word.word_type == CommandType.G for word in self._words)

    @property
    def is_setting(self) -> bool:
        """Returns True if the G-code line is a setting command (M3, M5, etc.)."""
        return any(word.word_type == CommandType.M for word in self._words)

    @property
    def is_program_marker(self) -> bool:
        """Returns True if the block is a program start/end marker (%)."""
        return any(word.word_type == WordType.PROGRAM_MARKER for word in self._words)

    @property
    def program_number(self) -> Decimal | None:
        """Returns the program number (O word), if any."""
        for word in self._words:
            if word.word_type == WordType.PROGRAM_NUMBER:
                return Decimal(word.value)
        return None

    @property
    def string_comment(self) -> str | None:
        """Returns the comment part of the G-code line, if any."""
        for word in self._words:
            if word.word_type == WordType.COMMENT:
                return str(word.value)
        return None

    @property
    def original_line_number(self) -> int | None:
        """Returns the original line number from when the block was parsed."""
        return self._original_line_number

    @property
    def original_line_number_text(self) -> str | None:
        """The line number exactly as written, so N010 does not export as N10."""
        return self._original_line_number_text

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
