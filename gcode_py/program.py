"""
Represents the Program
"""

from collections.abc import Iterable, Iterator, MutableSequence
from typing import LiteralString, overload

from gcode_py.code_block import CodeBlock


class Program(MutableSequence[CodeBlock]):
    _name: LiteralString | str
    _codeblocks: list[CodeBlock]

    def __init__(self, name: LiteralString | str):
        self._name = name
        self._codeblocks = []

    def __repr__(self) -> str:
        return f"Program({self._name})"

    def __str__(self) -> str:
        return self.to_string(line_numbers=True)

    def __len__(self) -> int:
        return len(self._codeblocks)

    @overload
    def __getitem__(self, index: int) -> CodeBlock: ...

    @overload
    def __getitem__(self, index: slice) -> list[CodeBlock]: ...

    def __getitem__(self, index: int | slice) -> CodeBlock | list[CodeBlock]:
        return self._codeblocks[index]

    @overload
    def __setitem__(self, index: int, value: CodeBlock) -> None: ...

    @overload
    def __setitem__(self, index: slice, value: Iterable[CodeBlock]) -> None: ...

    def __setitem__(self, index: int | slice, value: CodeBlock | Iterable[CodeBlock]) -> None:
        if isinstance(index, int):
            if not isinstance(value, CodeBlock):
                raise TypeError(f"Expected CodeBlock, got {type(value).__name__}")
            self._codeblocks[index] = value
        else:
            if isinstance(value, CodeBlock):
                raise TypeError("Expected Iterable[CodeBlock] for slice assignment")
            blocks = list(value)
            for block in blocks:
                if not isinstance(block, CodeBlock):
                    raise TypeError(f"Expected CodeBlock, got {type(block).__name__}")
            self._codeblocks[index] = blocks

    def __delitem__(self, index: int | slice) -> None:
        del self._codeblocks[index]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Program):
            return NotImplemented

        return self._name == other._name and self._codeblocks == other._codeblocks

    def __iter__(self) -> Iterator[CodeBlock]:
        return iter(self._codeblocks)

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, CodeBlock):
            return False
        return item in self._codeblocks

    def __add__(self, other: Program) -> Program:
        if not isinstance(other, Program):
            return NotImplemented

        new_program = Program(name=f"{self._name}+{other._name}")
        new_program._codeblocks = self._codeblocks + other._codeblocks
        return new_program

    def insert(self, index: int, value: CodeBlock) -> None:
        """Insert a code block at the given index."""
        if not isinstance(value, CodeBlock):
            raise TypeError(f"Expected CodeBlock, got {type(value).__name__}")
        self._codeblocks.insert(index, value)

    def pop(self, index: int = -1) -> CodeBlock:
        """Remove and return the code block at the given index."""
        return self._codeblocks.pop(index)

    def to_string(
        self,
        *,
        line_numbers: bool = True,
        renumber: bool = False,
        start: int = 10,
        step: int = 10,
    ) -> str:
        """Export the program as a string.

        Args:
            line_numbers: Whether to include line numbers (N words).
            renumber: If True, generate new line numbers from position.
                      If False, preserve original line numbers when present.
            start: Starting line number (used when renumbering or block has no original).
            step: Increment between line numbers.

        Returns:
            The program as a G-code string.
        """
        if not line_numbers:
            return "\n".join(str(block) for block in self._codeblocks)

        if renumber:
            # Generate all line numbers from position
            return "\n".join(
                f"N{start + (i * step)} {block}" for i, block in enumerate(self._codeblocks)
            )

        # Preserve original line numbers, only emit N when original had one
        lines: list[str] = []
        for block in self._codeblocks:
            if block.original_line_number is not None:
                lines.append(f"N{block.original_line_number} {block}")
            else:
                lines.append(str(block))

        return "\n".join(lines)

    @classmethod
    def from_string(cls, name: LiteralString | str, data: LiteralString | str) -> Program:
        program = cls(name)
        lines = data.strip().splitlines()
        code_blocks = [CodeBlock.from_string(line) for line in lines]
        program._codeblocks = code_blocks
        return program

    @property
    def name(self) -> str:
        return self._name
