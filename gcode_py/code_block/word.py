from __future__ import annotations

from decimal import Decimal

from .command_type import CommandType
from .word_type import WordType

#: Word types whose value is free text rather than a number.
TEXT_WORD_TYPES = (WordType.COMMENT, WordType.PROGRAM_MARKER)


class Word:
    """
    Represents a G-code word, which consists of a letter (word type) and a numeric value.
    For example, in the G-code command "G1 X50 F1000", "X50" and "F1000" are words.

    Words are immutable value objects, like the Decimal they wrap. That keeps __hash__
    sound (the data model forbids hashing mutable objects) and means raw_value can never
    describe a value the word no longer holds. Use replace() to derive a changed copy.
    """

    __slots__ = ("_raw_value", "_value", "_word_type")

    def __init__(
        self,
        word_type: WordType | CommandType,
        value: Decimal | str,
        raw_value: str | None = None,
    ) -> None:
        self._word_type = word_type
        self._value: Decimal | str
        self._raw_value: str | None
        if isinstance(value, str) and word_type not in TEXT_WORD_TYPES:
            # Passing text means the caller cares how it is written, so keep it.
            self._value = Decimal(value)
            self._raw_value = value if raw_value is None else raw_value
        else:
            self._value = value
            self._raw_value = raw_value

    def replace(
        self,
        *,
        word_type: WordType | CommandType | None = None,
        value: Decimal | str | None = None,
    ) -> Word:
        """Return a new Word with the given fields changed.

        Changing the value drops raw_value, because the parsed text described the old
        one. Pass a string value to set both at once: replace(value="020060").
        """
        if value is None:
            # Value unchanged, so its original spelling still applies.
            return Word(word_type or self._word_type, self._value, self._raw_value)
        return Word(word_type or self._word_type, value)

    @property
    def word_type(self) -> WordType | CommandType:
        """The address letter this word carries."""
        return self._word_type

    @property
    def value(self) -> Decimal | str:
        """The numeric value, for counting with. Free text for comments and markers."""
        return self._value

    @property
    def raw_value(self) -> str | None:
        """The value exactly as written in the source, or None if never parsed.

        A Decimal cannot record how a number was spelled, and leading zeros carry no
        numeric information. Packed addresses need them: Fanuc's G76 P word is three
        2-digit fields, so P020060 and P20060 are different programs.
        """
        return self._raw_value

    @property
    def formatted_value(self) -> str:
        """The value as it should appear in G-code: the original spelling when known."""
        return self._raw_value if self._raw_value is not None else str(self._value)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Word):
            return NotImplemented
        return self.word_type == other.word_type and self.value == other.value

    def __hash__(self) -> int:
        return hash((self.word_type, self.value))

    def __str__(self) -> str:
        if self.word_type == WordType.COMMENT:
            return f"; {self.formatted_value}"
        if self.word_type is WordType.PROGRAM_MARKER:
            return f"%{self.formatted_value}"
        if self.word_type is WordType.LINE_NUMBER:
            return f"N{self.formatted_value}"
        return f"{self.word_type.value} {self.formatted_value}"

    def __repr__(self) -> str:
        return f"<Word {self.word_type.value}{self.formatted_value}>"

    @classmethod
    def from_string(cls, word: str) -> Word:
        """
        Create a Word instance from a string representation.
        For example, "X50" would create a Word with word_type=WordType.X and value=50.
        """
        # Check if we have a WordType or CommandType based on the first character
        word_type: WordType | CommandType
        if word[0] in WordType._value2member_map_:
            word_type = WordType(word[0])
        elif word[0] in CommandType._value2member_map_:
            word_type = CommandType(word[0])
        else:
            raise ValueError(f"Unknown word type: {word[0]}")

        # COMMENT and PROGRAM_MARKER carry free text, not a number. For a marker the
        # remainder is usually empty ("%"), but some posts append a file name.
        value: Decimal | str
        if word_type in TEXT_WORD_TYPES:
            value = word[1:].strip()  # Remove the leading ';' or '%' and any whitespace
            return cls(word_type=word_type, value=value)

        # For other word types, we expect a numeric value
        try:
            value = Decimal(word[1:])  # Convert the rest of the string to a Decimal
        except Exception as e:
            raise ValueError(f"Invalid value for word type {word_type.value}: {word[1:]}") from e

        # Keep the source text next to the Decimal so the word exports as it was written
        return cls(word_type=word_type, value=value, raw_value=word[1:])
