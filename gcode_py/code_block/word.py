from __future__ import annotations

from decimal import Decimal

from .command_type import CommandType
from .word_type import WordType


class Word:
    """
    Represents a G-code word, which consists of a letter (word type) and a numeric value.
    For example, in the G-code command "G1 X50 F1000", "X50" and "F1000" are words.
    """

    def __init__(self, word_type: WordType | CommandType, value: Decimal | str) -> None:
        self.word_type = word_type
        self.value: Decimal | str
        if isinstance(value, str) and word_type != WordType.COMMENT:
            self.value = Decimal(value)
        else:
            self.value = value

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Word):
            return NotImplemented
        return self.word_type == other.word_type and self.value == other.value

    def __str__(self) -> str:
        if self.word_type == WordType.COMMENT:
            return f"; {self.value}"
        if self.word_type is WordType.LINE_NUMBER:
            return f"N{self.value}"
        return f"{self.word_type.value} {self.value}"

    def __repr__(self) -> str:
        return f"<Word {self.word_type.value}{self.value}>"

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

        # If the word type is COMMENT, we treat the rest of the string as the comment value
        value: Decimal | str
        if word_type == WordType.COMMENT:
            value = word[1:].strip()  # Remove the leading ';' and any whitespace
            return cls(word_type=word_type, value=value)

        # For other word types, we expect a numeric value
        try:
            value = Decimal(word[1:])  # Convert the rest of the string to a Decimal
        except Exception as e:
            raise ValueError(f"Invalid value for word type {word_type.value}: {word[1:]}") from e

        # Return a new Word instance with the parsed word type and value
        return cls(word_type=word_type, value=value)
