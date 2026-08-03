"""
Represents the Program
"""

from typing import LiteralString

from gcode_py.code_block import CodeBlock


class Program:
    _name: LiteralString
    _commands: tuple[CodeBlock, ...]

    def __init__(self, name: LiteralString):
        self._name = name

    def __repr__(self) -> str:
        return f"Program({self._name})"

    def __len__(self) -> int:
        return len(self._commands)

    def __getitem__(self, index: int) -> CodeBlock:
        return self._commands[index]

    @classmethod
    def from_string(cls, name: LiteralString, data: LiteralString) -> Program:
        program = cls(name)
        lines = data.strip().splitlines()
        code_blocks = tuple(CodeBlock.from_string(line) for line in lines)
        program._commands = code_blocks
        return program

    @property
    def name(self):
        return self._name
