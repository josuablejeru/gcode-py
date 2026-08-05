# How to edit a program

A block is immutable. Every edit returns a new block. To change the program, assign the
new block into it.

```pycon
>>> from decimal import Decimal
>>> from gcode import Program, CodeBlock, Word, WordType

>>> program = Program.from_string("part", "N10 G1 X50 F1000\nN20 G1 X60 F1000\nN30 M30")

```

## Change one value

Use {py:meth}`CodeBlock.replace_value <gcode.CodeBlock.replace_value>`. It finds the
first word with that address.

```pycon
>>> program[0] = program[0].replace_value(WordType.F, Decimal(2500))
>>> print(program[0])
G1 X50 F2500

```

The method raises {py:exc}`ValueError` if the block has no such word. A typo therefore
cannot pass without notice.

```pycon
>>> program[2].replace_value(WordType.F, Decimal(100))
Traceback (most recent call last):
    ...
ValueError: No F word in block: M30

```

## Change a value in every block

Use {py:func}`enumerate`. It gives you the index and the block together, and you need
the index for the assignment.

```pycon
>>> for index, block in enumerate(program):
...     if block.feed_rate is not None:
...         program[index] = block.replace_value(WordType.F, Decimal(800))
...
>>> print(program.to_string())
N10 G1 X50 F800
N20 G1 X60 F800
N30 M30

```

## Add a word to a block

Use {py:meth}`CodeBlock.insert_word <gcode.CodeBlock.insert_word>`. The index is the
position in the block.

```pycon
>>> block = CodeBlock.from_string("G1 X10")
>>> print(block.insert_word(2, Word(WordType.F, Decimal(500))))
G1 X10 F500

```

## Remove a word from a block

Use {py:meth}`CodeBlock.remove_word <gcode.CodeBlock.remove_word>`.

```pycon
>>> block = CodeBlock.from_string("G1 X10 F500")
>>> print(block.remove_word(2))
G1 X10

```

## Replace a whole word

Use {py:meth}`CodeBlock.replace_word <gcode.CodeBlock.replace_word>` when you want to
change the address as well as the value.

```pycon
>>> block = CodeBlock.from_string("G1 X10 F500")
>>> print(block.replace_word(1, Word(WordType.Y, Decimal(10))))
G1 Y10 F500

```

## Add, insert and delete blocks

A program is a {py:class}`~collections.abc.MutableSequence`. Use the list operations.

```pycon
>>> program = Program.from_string("part", "G21\nG90")
>>> program.append(CodeBlock.from_string("M30"))
>>> program.insert(0, CodeBlock.from_string("%"))
>>> del program[2]
>>> print(program.to_string())
%
G21
M30

```

## Join two programs

The `+` operator makes a third program. It does not change either input.

```pycon
>>> header = Program.from_string("header", "G21\nG90")
>>> body = Program.from_string("body", "G1 X10 F500")
>>> whole = header + body
>>> whole.name
'header+body'
>>> print(whole.to_string())
G21
G90
G1 X10 F500

```

The two inputs share their blocks with the result. This is safe, because a block cannot
change. An edit in `whole` cannot reach `header`.

```pycon
>>> whole[0] = CodeBlock.from_string("G20")
>>> print(header.to_string())
G21
G90

```

## Keep a packed value readable

Some addresses are digit fields, not quantities. `P020060` in a Fanuc `G76` is three
2-digit fields. To write such a value, pass a string. The library keeps the text.

```pycon
>>> word = Word(WordType.P, "020060")
>>> word.raw_value
'020060'
>>> print(CodeBlock(word))
P020060

```

If you pass a {py:class}`~decimal.Decimal`, the leading zero disappears, and the meaning
changes.

```pycon
>>> print(CodeBlock(Word(WordType.P, Decimal("020060"))))
P20060

```

The [value fidelity page](../explanation/value-fidelity.md) explains this in full.
