# The data model

The library has three classes, and only one of them can change.

| Class | Can it change? | What it is |
| --- | --- | --- |
| {py:class}`~gcode.Program` | Yes | A mutable sequence of blocks |
| {py:class}`~gcode.CodeBlock` | No | An immutable tuple of words |
| {py:class}`~gcode.Word` | No | An immutable value object |

This page explains that decision.

## The problem: a hash must not move

Python keeps an object in a dictionary by its hash. The language reference is direct
about the condition: if the hash of an object changes, the object goes into the wrong
bucket, and an equal object no longer finds it.

A `CodeBlock` hashes a tuple of `Word` objects. CPython also caches the hash of a
tuple. A mutable `Word` therefore caused a permanent fault: a change to the word left
the hash of the block stale forever.

This test holds the door shut:

```pycon
>>> from gcode import CodeBlock

>>> block = CodeBlock.from_string("X5")
>>> lookup = {block: "found"}
>>> lookup[CodeBlock.from_string("X5")]
'found'

```

An edit makes a new block. The block in the dictionary keeps its hash, and the
dictionary still works.

```pycon
>>> from decimal import Decimal
>>> from gcode import WordType

>>> edited = block.replace_value(WordType.X, Decimal(9))
>>> print(edited)
X9
>>> print(block)
X5
>>> lookup[CodeBlock.from_string("X5")]
'found'

```

## Why sharing is then safe

{py:meth}`Program.__add__ <gcode.Program.__add__>` does not copy the blocks. The new
program holds the same block objects as the two inputs.

With mutable blocks this would be a trap: an edit in the result would reach into the
source. Immutability removes the trap, so the library needs no defensive copy.

```pycon
>>> from gcode import Program

>>> left = Program.from_string("left", "X5")
>>> right = Program.from_string("right", "X5")
>>> combined = left + right

>>> combined[0] = combined[0].replace_value(WordType.X, Decimal(9))
>>> print(combined.to_string())
X9
X5
>>> print(left.to_string())
X5

```

The same argument applies to a `Word` that two blocks share.

## Why the program stays mutable

A program is a list of lines. Users expect `program[3] = block`, `append` and `del` to
work, because those are the operations for a list. `Program` therefore implements
{py:class}`~collections.abc.MutableSequence`, and the whole list protocol follows.

The cost is that a program is not hashable. That is correct, and Python enforces the
same rule for a built-in list.

```pycon
>>> hash(Program.from_string("test", "G21"))
Traceback (most recent call last):
    ...
TypeError: unhashable type: 'Program'

```

## The result: one rule for every edit

The design gives one pattern. You use it everywhere:

1. Take the block out of the program.
2. Derive a new block with `replace_value`, `replace_word`, `insert_word` or
   `remove_word`.
3. Put the new block back into the program.

```pycon
>>> program = Program.from_string("part", "N10 G1 X10 F500")
>>> program[0] = program[0].replace_value(WordType.F, Decimal(2000))
>>> print(program.to_string())
N10 G1 X10 F2000

```

The program is the one layer that changes. Everything below it is a value.

## Where the line number lives

A line number is not an instruction. `N10` labels the block; it does not tell the
machine to do anything. The library therefore keeps it outside the words.

Two consequences follow.

First, `str()` on a block does not show the number:

```pycon
>>> print(CodeBlock.from_string("N10 G1 X50"))
G1 X50

```

Second, two blocks with the same instruction are equal, whatever their numbers are. The
number is metadata, not identity.

```pycon
>>> CodeBlock.from_string("N10 G1 X50") == CodeBlock.from_string("N90 G1 X50")
True

```

An edit must therefore carry the number across to the new block, because the number is
not in the words that the edit rebuilds.

```pycon
>>> block = CodeBlock.from_string("N010 G1 X10")
>>> edited = block.replace_value(WordType.X, Decimal(99))
>>> edited.original_line_number_text
'010'

```
