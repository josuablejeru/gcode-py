# Tutorial: for Python developers

You know Python. This lesson teaches you G-code through the data model.

At the end you can read a program, find a command, change it and write the program
back.

## Step 1: the three things in G-code

G-code has three levels. The library has one class for each level.

| G-code level | Example | Class |
| --- | --- | --- |
| A program | a whole `.nc` file | {py:class}`~gcode.Program` |
| A block (one line) | `G1 X50 F1000` | {py:class}`~gcode.CodeBlock` |
| A word | `X50` | {py:class}`~gcode.Word` |

A **word** is a letter and a number. The letter is the address. It says what the number
means. In `X50`, the letter `X` means a position on the X axis, and `50` is the value.

A **block** is one line. It is a list of words. The machine does the whole block at the
same time.

A **program** is the list of blocks, in order.

## Step 2: parse a program

Use {py:meth}`Program.from_string <gcode.Program.from_string>`. Give the program a name
and the text.

```pycon
>>> from gcode import Program

>>> source = """N10 G21 ; millimetres
... N20 G90
... N30 G0 X0 Y0
... N40 G1 X50 Y25 F1000 ; cut the slot
... N50 M30"""

>>> program = Program.from_string("slot", source)
>>> len(program)
5

```

The parser drops empty lines. It keeps everything else.

## Step 3: a program is a sequence

{py:class}`~gcode.Program` is a
{py:class}`~collections.abc.MutableSequence`. Every list operation works on it.

```pycon
>>> print(program[3])
G1 X50 Y25 F1000 ; cut the slot
>>> [str(block) for block in program[1:3]]
['G90', 'G0 X0 Y0']

```

The `N` word is a line number, not an instruction. `str()` leaves it out. The library
keeps it as metadata.

```pycon
>>> program[3].original_line_number
40

```

## Step 4: ask a block what it does

You do not read the text a second time. The block answers questions about itself.

```pycon
>>> block = program[3]
>>> print(block.feed_rate)
1000
>>> print(block.position)
Point(x=Decimal('50'), y=Decimal('25'), z=None)
>>> print(block.string_comment)
cut the slot

```

`position` gives you a {py:class}`~gcode.Point`. A `Point` is a
{py:class}`~typing.NamedTuple`, so you unpack it or you use the names.

```pycon
>>> x, y, z = block.position
>>> print(x, y, z)
50 25 None

```

The values are {py:class}`~decimal.Decimal`, not `float`. A machine position of 0.1 mm
must stay 0.1 mm. Binary floats cannot do that.

```pycon
>>> from decimal import Decimal
>>> block.position.x + Decimal("0.05")
Decimal('50.05')

```

## Step 5: change a block

Blocks are immutable. A method does not change the block. It returns a **new** block.

```pycon
>>> from gcode import WordType

>>> faster = block.replace_value(WordType.F, Decimal(2500))
>>> print(faster)
G1 X50 Y25 F2500 ; cut the slot
>>> print(block)
G1 X50 Y25 F1000 ; cut the slot

```

The original block did not change. To change the program, put the new block back:

```pycon
>>> program[3] = faster
>>> print(program[3])
G1 X50 Y25 F2500 ; cut the slot

```

This is the rule for every edit:

1. Get the block.
2. Derive a new block.
3. Assign the new block into the program.

The [data model page](../explanation/data-model.md) explains why the library works
like this.

## Step 6: write the program back

{py:meth}`Program.to_string <gcode.Program.to_string>` gives you the text.

```pycon
>>> print(program.to_string())
N10 G21 ; millimetres
N20 G90
N30 G0 X0 Y0
N40 G1 X50 Y25 F2500 ; cut the slot
N50 M30

```

Only the feed rate is different. The line numbers, the comments and the other values
are the same as the input.

To save the program, write the text to a file:

```pycon
>>> from pathlib import Path
>>> from tempfile import mkdtemp

>>> target = Path(mkdtemp()) / "slot.nc"
>>> written = target.write_text(program.to_string())
>>> print(target.read_text().splitlines()[3])
N40 G1 X50 Y25 F2500 ; cut the slot

```

## What you learned

- A program holds blocks. A block holds words.
- A program is a mutable sequence. A block and a word are immutable.
- You edit with `replace_value`, and you assign the result back.
- `to_string()` keeps the input formatting.

## Next steps

- The [how-to guides](../how-to/index.md) show one recipe for each task.
- The [value fidelity page](../explanation/value-fidelity.md) explains why `T0101`
  never becomes `T101`.

```{tip}
Now tell me what you build. Which controller do you drive, and which problem brought
you here? Write in the
[discussions](https://github.com/josuablejeru/gcode-py/discussions). Your answer sets
which dialect I support next.
```
