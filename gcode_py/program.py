"""
Represents the Program
"""

from collections.abc import Iterator
from typing import LiteralString

from gcode_py.code_block import CodeBlock


class Program:
    _name: LiteralString
    _codeblocks: tuple[CodeBlock, ...]

    def __init__(self, name: LiteralString):
        self._name = name
        self._codeblocks = ()

    def __repr__(self) -> str:
        return f"Program({self._name})"

    def __len__(self) -> int:
        return len(self._codeblocks)

    def __getitem__(self, index: int) -> CodeBlock:
        return self._codeblocks[index]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Program):
            return NotImplemented

        return self._name == other._name and self._codeblocks == other._codeblocks

    def __iter__(self) -> Iterator[CodeBlock]:
        return iter(self._codeblocks)

    @classmethod
    def from_string(cls, name: LiteralString, data: LiteralString) -> Program:
        program = cls(name)
        lines = data.strip().splitlines()
        code_blocks = tuple(CodeBlock.from_string(line) for line in lines)
        program._codeblocks = code_blocks
        return program

    def to_string(self) -> str:
        return "\n".join(str(block) for block in self._codeblocks)

    @property
    def name(self) -> str:
        return self._name
