# Tutorial: for machinists

You know G-code. This lesson teaches you the Python that you need to work with it.

At the end you can load a program, find every feed rate, change one of them and save
the file.

## Step 1: start Python

Type `python` in a terminal. You get a prompt, `>>>`. Type one line, and press Enter.
Python answers immediately.

In this lesson, a line that starts with `>>>` is a line that you type. A line below it
is the answer.

First, load the library:

```pycon
>>> from gcode import Program

```

Nothing happens. That is correct. The line only makes the tool available.

## Step 2: load a program

A G-code program is text. Put the text between three quotation marks. Python then
keeps the line breaks.

```pycon
>>> source = """N10 G21
... N20 G90
... N30 G0 X0 Y0
... N40 G1 X50 Y25 F1000
... N50 M30"""

```

The `...` is the prompt for a line that continues. You do not type it.

Now make the program. Give it a name. The name is for you, not for the machine.

```pycon
>>> program = Program.from_string("slot", source)

```

## Step 3: look at the program

Ask how many blocks the program has:

```pycon
>>> len(program)
5

```

Ask for one block. Python counts from **zero**. Block 0 is the first line.

```pycon
>>> print(program[0])
G21
>>> print(program[3])
G1 X50 Y25 F1000

```

`print` writes the block as G-code. The `N` word is not there, because the library
holds the line number separately. The number comes back when you save the file.

Count from the end with a minus sign:

```pycon
>>> print(program[-1])
M30

```

## Step 4: look at every block

A loop does the same thing to each block. The two lines below the `for` line have four
spaces in front of them. Python needs those spaces.

```pycon
>>> for block in program:
...     print(block)
...
G21
G90
G0 X0 Y0
G1 X50 Y25 F1000
M30

```

Now ask each block for its feed rate. A block without an `F` word answers `None`.

```pycon
>>> for block in program:
...     if block.feed_rate is not None:
...         print(block.feed_rate)
...
1000

```

`is not None` means "the block has one". This is how you skip the blocks that do not
carry the word.

## Step 5: change a feed rate

A block does not change. You make a new block, and you put it in the old position.

You need two more names. `WordType.F` is the feed rate address. `Decimal` is the number
type that the library uses. It keeps decimal places exact, which a normal computer
number does not.

```pycon
>>> from decimal import Decimal
>>> from gcode import WordType

>>> program[3] = program[3].replace_value(WordType.F, Decimal(2500))
>>> print(program[3])
G1 X50 Y25 F2500

```

Read the middle line from the right. It takes block 3, it makes a copy with a new feed
rate, and it puts that copy back at position 3.

To change every feed rate, use a loop. `enumerate` gives you the position and the
block at the same time.

```pycon
>>> for index, block in enumerate(program):
...     if block.feed_rate is not None:
...         program[index] = block.replace_value(WordType.F, Decimal(800))
...
>>> print(program[3])
G1 X50 Y25 F800

```

## Step 6: save the file

`to_string()` gives you the whole program as text.

```pycon
>>> print(program.to_string())
N10 G21
N20 G90
N30 G0 X0 Y0
N40 G1 X50 Y25 F800
N50 M30

```

The line numbers are back, and they are the numbers from the input. Only the feed rate
is different.

Write the text to a file:

```pycon
>>> from pathlib import Path
>>> from tempfile import mkdtemp

>>> folder = Path(mkdtemp())
>>> written = Path(folder / "slot.nc").write_text(program.to_string())

```

To use your own folder, put the path in the quotation marks:

```python
Path("/Users/me/programs/slot.nc").write_text(program.to_string())
```

To read a file from the disk, do the opposite:

```python
text = Path("/Users/me/programs/slot.nc").read_text()
program = Program.from_string("slot", text)
```

## What you learned

- `Program.from_string(name, text)` makes a program from G-code.
- `len(program)` counts the blocks, and `program[0]` gives you the first one.
- A `for` loop looks at each block.
- `block.feed_rate` and `block.position` read the words for you.
- An edit makes a new block. You put it back with `program[index] = new_block`.
- `program.to_string()` gives the G-code back, with your original formatting.

## Next steps

- The [how-to guides](../how-to/index.md) show one recipe for each task.
- The [Jupyter guide](../how-to/use-jupyter.md) shows a program as a formatted list in
  a notebook.

```{tip}
Now tell me about your shop. Which machine do you run, which controller does it use,
and which job made you look for this? Write in the
[discussions](https://github.com/josuablejeru/gcode-py/discussions). I build the parser
against real programs, so your answer sets which controller works next.
```
