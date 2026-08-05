from importlib.metadata import PackageNotFoundError, version

from .code_block import CodeBlock, CommandType, Point, Word, WordType
from .program import Program

try:
    # pyproject.toml holds the one version. Reading it back from the installed
    # metadata keeps a second copy out of the source, where it would drift.
    __version__ = version("gcode-nc")
except PackageNotFoundError:
    __version__ = "0.0.0.dev0"

__all__ = ["Program", "CodeBlock", "Word", "WordType", "CommandType", "Point"]
