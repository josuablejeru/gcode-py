"""
Represents the Program
"""

from collections.abc import Iterable, MutableSequence
from typing import overload

from gcode_py.code_block import CodeBlock
from gcode_py.ipython.render import render_program_html


class Program(MutableSequence[CodeBlock]):
    _name: str
    _codeblocks: list[CodeBlock]

    def __init__(self, name: str, blocks: Iterable[CodeBlock] | None = None):
        self._name = name
        self._codeblocks = list(blocks) if blocks is not None else []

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
        """Compares two Program instances for equality based on their code blocks."""
        if not isinstance(other, Program):
            return NotImplemented

        return self._codeblocks == other._codeblocks

    def __add__(self, other: Program) -> Program:
        if not isinstance(other, Program):
            return NotImplemented

        return Program(f"{self._name}+{other._name}", self._codeblocks + other._codeblocks)

    def insert(self, index: int, value: CodeBlock) -> None:
        """Insert a code block at the given index."""
        if not isinstance(value, CodeBlock):
            raise TypeError(f"Expected CodeBlock, got {type(value).__name__}")
        self._codeblocks.insert(index, value)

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
                      If False, preserve original line numbers when present and
                      emit no N word for blocks that never had one.
            start: Starting line number. Only used when renumber=True.
            step: Increment between line numbers. Only used when renumber=True.

        Returns:
            The program as a G-code string.
        """
        if not line_numbers:
            return "\n".join(str(block) for block in self._codeblocks)

        lines: list[str] = []

        if renumber:
            # Generate line numbers from position, skipping blocks that never take one
            number = start
            for block in self._codeblocks:
                if self._takes_line_number(block):
                    lines.append(f"N{number} {block}")
                    number += step
                else:
                    lines.append(str(block))

            return "\n".join(lines)

        # Preserve original line numbers, only emit N when original had one
        for block in self._codeblocks:
            if block.original_line_number is not None and self._takes_line_number(block):
                lines.append(f"N{block.original_line_number_text} {block}")
            else:
                lines.append(str(block))

        return "\n".join(lines)

    @staticmethod
    def _takes_line_number(block: CodeBlock) -> bool:
        """Whether a block may carry an N word.

        Program markers (%) and program-number (O) lines are never numbered on real
        controllers, and they must not consume a slot in the numbering sequence.
        """
        return not block.is_program_marker and block.program_number is None

    @classmethod
    def from_string(cls, name: str, data: str) -> Program:
        """Parse a G-code string into a program, skipping blank lines."""
        return cls(
            name, [CodeBlock.from_string(line) for line in data.splitlines() if line.strip()]
        )

    @property
    def name(self) -> str:
        return self._name

    def _repr_html_(self) -> str:
        """Return an HTML representation of the program for IPython/Jupyter."""

        return render_program_html(self)
