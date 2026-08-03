"""
Represents the Program
"""

from collections.abc import Iterator, Sequence
from typing import LiteralString, overload

from gcode_py.code_block import CodeBlock


class Program(Sequence[CodeBlock]):
    _name: LiteralString
    _codeblocks: tuple[CodeBlock, ...]

    def __init__(self, name: LiteralString):
        self._name = name
        self._codeblocks = ()

    def __repr__(self) -> str:
        return f"Program({self._name})"

    def __str__(self) -> str:
        return "\n".join(str(block) for block in self._codeblocks)

    def __len__(self) -> int:
        return len(self._codeblocks)

    @overload
    def __getitem__(self, index: int) -> CodeBlock: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[CodeBlock, ...]: ...

    def __getitem__(self, index: int | slice) -> CodeBlock | tuple[CodeBlock, ...]:
        return self._codeblocks[index]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Program):
            return NotImplemented

        return self._name == other._name and self._codeblocks == other._codeblocks

    def __iter__(self) -> Iterator[CodeBlock]:
        return iter(self._codeblocks)

    def __add__(self, other: Program) -> Program:
        if not isinstance(other, Program):
            return NotImplemented

        new_program = Program(name=f"{self._name}+{other._name}")
        new_program._codeblocks = self._codeblocks + other._codeblocks
        return new_program

    @classmethod
    def from_string(cls, name: LiteralString, data: LiteralString) -> Program:
        program = cls(name)
        lines = data.strip().splitlines()
        code_blocks = tuple(CodeBlock.from_string(line) for line in lines)
        program._codeblocks = code_blocks
        return program

    @property
    def name(self) -> str:
        return self._name
