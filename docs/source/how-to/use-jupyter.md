# How to use a Jupyter notebook

A notebook shows a {py:class}`~gcode.Program` as a formatted list of blocks. You do not
call a display function. Put the program on the last line of a cell, and the notebook
does the rest.

```python
from gcode import Program

program = Program.from_string("part", open("part.nc").read())
program
```

The cell shows the program name as a heading, and the blocks below it.

## Install the notebook

The library itself needs no dependency for this. IPython reads the display method if
IPython is there.

```console
$ uv pip install git+https://github.com/josuablejeru/gcode-py jupyterlab
```

## The rule for long programs

The output shows the first 10 blocks. After that it shows a count of the rest. A
production program of 20 000 lines therefore does not fill your notebook.

```pycon
>>> from gcode import Program, CodeBlock

>>> program = Program("large", [CodeBlock.from_string(f"G1 X{n}") for n in range(25)])
>>> html = program._repr_html_()
>>> "15 more blocks" in html
True

```

To see every block, print the program instead. `print` uses the exporter, not the
notebook display.

```pycon
>>> program = Program.from_string("part", "N10 G21\nN20 G1 X5")
>>> print(program)
N10 G21
N20 G1 X5

```

## Safety of the output

The renderer escapes the program name and the text of every block. A comment that holds
markup cannot change the page.

```pycon
>>> program = Program("demo", [CodeBlock.from_string("G1 X1 ; a < b & c")])
>>> "a &lt; b &amp; c" in program._repr_html_()
True

```

## A notebook workflow

A notebook is useful because you inspect a program between the edits.

1. Read the file into a program.
2. Show the program. Check that the parser understood it.
3. Filter the blocks that interest you.
4. Change them.
5. Show the program again.
6. Write the file.

```pycon
>>> from decimal import Decimal
>>> from gcode import WordType

>>> program = Program.from_string("part", "N10 G1 X5 F100\nN20 G1 X9 F100")
>>> [str(b) for b in program if b.feed_rate == Decimal(100)]
['G1 X5 F100', 'G1 X9 F100']

>>> for index, block in enumerate(program):
...     if block.feed_rate == Decimal(100):
...         program[index] = block.replace_value(WordType.F, Decimal(450))
...
>>> print(program.to_string())
N10 G1 X5 F450
N20 G1 X9 F450

```
