# How to control line numbers

The `N` word is a label, not an instruction. The library holds it separately from the
words of a block. {py:meth}`Program.to_string <gcode.Program.to_string>` has three
modes.

```pycon
>>> from gcode import Program

>>> program = Program.from_string("part", "%\nO1234\nN10 G21\nN20 G1 X5 F100\nM30")

```

## Keep the original numbers

This is the default. A block that came with a number keeps it. A block that came
without one gets none.

```pycon
>>> print(program.to_string())
%
O1234
N10 G21
N20 G1 X5 F100
M30

```

The last block had no `N` word in the input, so it has none in the output.

## Remove every number

Pass `line_numbers=False`.

```pycon
>>> print(program.to_string(line_numbers=False))
%
O1234
G21
G1 X5 F100
M30

```

## Generate new numbers

Pass `renumber=True`. Set the first number with `start`, and the distance with `step`.

```pycon
>>> print(program.to_string(renumber=True, start=100, step=5))
%
O1234
N100 G21
N105 G1 X5 F100
N110 M30

```

Every block now has a number, including the block that had none before.

```{note}
`start` and `step` work only with `renumber=True`. The other modes ignore them.
```

## Blocks that never take a number

Two kinds of block never get an `N` word, and they never use a number from the
sequence:

- the program marker, `%`
- the program number, `O1234`

Real controllers do not number these lines. In the example above, the numbering starts
at the third block, and `%` and `O1234` do not consume `N100` or `N105`.

## Keep the exact spelling of a number

A number such as `N010` keeps its leading zero.

```pycon
>>> program = Program.from_string("part", "N010 G1 X5")
>>> print(program.to_string())
N010 G1 X5

```

The numeric value is available too:

```pycon
>>> program[0].original_line_number
10
>>> program[0].original_line_number_text
'010'

```

## Keep the number through an edit

An edit returns a new block. The new block carries the line number of the old one.

```pycon
>>> from decimal import Decimal
>>> from gcode import WordType

>>> program = Program.from_string("part", "N010 G1 X10 F500")
>>> program[0] = program[0].replace_value(WordType.F, Decimal(2000))
>>> print(program.to_string())
N010 G1 X10 F2000

```
