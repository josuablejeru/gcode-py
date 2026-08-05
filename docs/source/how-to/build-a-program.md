# How to build a program

You do not need an input file. Build a program from nothing, and write it to disk.

## Start an empty program

```pycon
>>> from decimal import Decimal
>>> from gcode import Program, CodeBlock, Word, WordType

>>> program = Program("facing")
>>> len(program)
0

```

## Add blocks from text

{py:meth}`CodeBlock.from_string <gcode.CodeBlock.from_string>` parses one line. This is
the shortest way to write a fixed block.

```pycon
>>> program.append(CodeBlock.from_string("G21 ; millimetres"))
>>> program.append(CodeBlock.from_string("G90 ; absolute"))
>>> program.append(CodeBlock.from_string("M3 S12000"))
>>> print(program.to_string())
G21 ; millimetres
G90 ; absolute
M3 S12000

```

## Add blocks from words

Build a block from {py:class}`~gcode.Word` objects when the values come from a
calculation. This keeps the numbers as numbers.

```pycon
>>> from gcode import CommandType

>>> block = CodeBlock(
...     Word(CommandType.G, Decimal(1)),
...     Word(WordType.X, Decimal("12.5")),
...     Word(WordType.F, Decimal(600)),
... )
>>> print(block)
G1 X12.5 F600

```

## Generate a toolpath in a loop

This is the reason to script G-code. Python makes the passes, and the library makes the
text.

```pycon
>>> program = Program("steps")
>>> program.append(CodeBlock.from_string("G21"))
>>> program.append(CodeBlock.from_string("G90"))

>>> depth = Decimal("0.5")
>>> for pass_number in range(1, 4):
...     z = -depth * pass_number
...     program.append(
...         CodeBlock(
...             Word(CommandType.G, Decimal(1)),
...             Word(WordType.Z, z),
...             Word(WordType.F, Decimal(300)),
...         )
...     )
...
>>> program.append(CodeBlock.from_string("M30"))
>>> print(program.to_string())
G21
G90
G1 Z-0.5 F300
G1 Z-1.0 F300
G1 Z-1.5 F300
M30

```

The depths are exact. {py:class}`~decimal.Decimal` does not have the rounding error of
a binary float.

```pycon
>>> Decimal("0.1") * 3
Decimal('0.3')
>>> 0.1 * 3
0.30000000000000004

```

## Add line numbers

A program that you build has no line numbers. Ask the exporter to generate them.

```pycon
>>> print(program.to_string(renumber=True, start=10, step=10))
N10 G21
N20 G90
N30 G1 Z-0.5 F300
N40 G1 Z-1.0 F300
N50 G1 Z-1.5 F300
N60 M30

```

See [How to control line numbers](control-line-numbers.md) for the rules.

## Write the file

```pycon
>>> from pathlib import Path
>>> from tempfile import mkdtemp

>>> target = Path(mkdtemp()) / "steps.nc"
>>> written = target.write_text(program.to_string(renumber=True))
>>> print(target.read_text().splitlines()[0])
N10 G21

```

`to_string()` does not end with a line break. Add one if your controller needs it:

```pycon
>>> written = target.write_text(program.to_string() + "\n")
>>> target.read_text().endswith("\n")
True

```
