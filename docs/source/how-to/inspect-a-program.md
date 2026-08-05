# How to inspect a program

A block answers questions about itself. You do not parse the text a second time.

```pycon
>>> from decimal import Decimal
>>> from gcode import Program, WordType

>>> source = """N10 G21 ; millimetres
... N20 G90
... N30 G0 X0 Y0
... N40 G1 X50 Y25 F1000 ; cut the slot
... N50 G1 Z-2 F250
... N60 M5
... N70 M30"""
>>> program = Program.from_string("slot", source)

```

## Find the positions

{py:attr}`CodeBlock.position <gcode.CodeBlock.position>` gives a
{py:class}`~gcode.Point`, or `None` when the block moves no axis.

```pycon
>>> for block in program:
...     if block.position is not None:
...         print(block.position)
...
Point(x=Decimal('0'), y=Decimal('0'), z=None)
Point(x=Decimal('50'), y=Decimal('25'), z=None)
Point(x=None, y=None, z=Decimal('-2'))

```

An axis that the block does not name is `None`. This is not zero. The machine keeps the
last value.

## Find the feed rates

```pycon
>>> feeds = [block.feed_rate for block in program if block.feed_rate is not None]
>>> feeds
[Decimal('1000'), Decimal('250')]
>>> max(feeds)
Decimal('1000')

```

{py:attr}`CodeBlock.spindle_speed <gcode.CodeBlock.spindle_speed>` reads the `S` word in
the same way.

## Find the deepest Z

The values are {py:class}`~decimal.Decimal`, so the usual functions work.

```pycon
>>> depths = [b.position.z for b in program if b.position and b.position.z is not None]
>>> min(depths)
Decimal('-2')

```

## Read the comments

```pycon
>>> for block in program:
...     if block.string_comment is not None:
...         print(block.string_comment)
...
millimetres
cut the slot

```

## Sort the blocks by type

Two properties classify a block:

- {py:attr}`CodeBlock.is_movement <gcode.CodeBlock.is_movement>` is true when the block
  has a `G` word.
- {py:attr}`CodeBlock.is_setting <gcode.CodeBlock.is_setting>` is true when the block
  has an `M` word.

```pycon
>>> len([b for b in program if b.is_movement])
5
>>> len([b for b in program if b.is_setting])
2

```

```{warning}
`is_movement` is true for **every** `G` word, and not only for a motion command. `G21`
and `G90` set a mode, but they answer `True`. To find real motion, test the position as
well.
```

```pycon
>>> real_motion = [b for b in program if b.is_movement and b.position is not None]
>>> len(real_motion)
3

```

## Look at the words in a block

A block is a sequence of {py:class}`~gcode.Word` objects.

```pycon
>>> block = program[3]
>>> len(block)
5
>>> [word.word_type.value for word in block]
['G', 'X', 'Y', 'F', ';']

```

Each word carries a value and the text that it came from.

```pycon
>>> word = block[1]
>>> word.value
Decimal('50')
>>> word.raw_value
'50'

```

## Read the line numbers

`str()` on a block leaves out the `N` word. The number stays as metadata.

```pycon
>>> print(program[3])
G1 X50 Y25 F1000 ; cut the slot
>>> program[3].original_line_number
40

```

Two blocks with the same instruction are equal, even with different line numbers. The
line number is not part of the identity of a block.

```pycon
>>> from gcode import CodeBlock
>>> CodeBlock.from_string("N10 G1 X5") == CodeBlock.from_string("N99 G1 X5")
True

```

## Count the tools

```pycon
>>> program = Program.from_string("job", "T0101 M6\nG1 X1\nT0202 M6\nG1 X2")
>>> tools = [w.raw_value for b in program for w in b if w.word_type == WordType.T]
>>> tools
['0101', '0202']

```

Read `raw_value`, not `value`, for a tool word. `T0101` means tool 01 with offset 01.
The number 101 loses that.
