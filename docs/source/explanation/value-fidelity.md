# Value fidelity

This is the most important idea in the library.

A G-code value has two jobs. It is a **quantity** that you calculate with, and it is a
**text** that the controller reads. Usually the two agree. Sometimes they do not, and
then a library that keeps only the quantity destroys the program.

## The problem: some addresses are digit fields

On a Fanuc lathe, `G76` cuts a thread. Its `P` word is not one number. It is three
2-digit fields joined together:

```text
P020060
  02      finishing passes
    00    chamfer amount
      60  thread angle in degrees
```

Read `P020060` as a quantity, and you get 20060. Write that quantity back, and the
leading zero disappears. The controller then reads `P20060`, which is 20 passes, 06
chamfer and a 0-degree angle. **The part is wrong, and nothing reported an error.**

The lathe tool word has the same shape. `T0101` is tool 01 with offset 01. `T101` is a
different four-digit field.

A `Decimal` cannot save you here. A leading zero carries no numeric information, so no
number type can record it.

## The solution: keep both

Every {py:class}`~gcode.Word` keeps the quantity **and** the text that it came from.

```pycon
>>> from gcode import CodeBlock

>>> block = CodeBlock.from_string("G76 P020060 Q100 R0.05")
>>> word = block[1]
>>> word.value
Decimal('20060')
>>> word.raw_value
'020060'

```

The exporter writes `raw_value` when it exists. The program therefore comes back
unchanged.

```pycon
>>> print(block)
G76 P020060 Q100 R0.05

```

`raw_value` also makes a packed word readable, field by field. The `Decimal` cannot do
that.

```pycon
>>> word.raw_value[0:2]   # finishing passes
'02'
>>> word.raw_value[2:4]   # chamfer
'00'
>>> word.raw_value[4:6]   # thread angle
'60'

```

## The rule: the text must not outlive the value

A stale text is worse than no text. If you change the value, the old spelling describes
a number that the word no longer holds. The library therefore drops it.

```pycon
>>> from decimal import Decimal

>>> word = CodeBlock.from_string("X05")[0]
>>> word.raw_value
'05'
>>> changed = word.replace(value=Decimal("7.5"))
>>> changed.raw_value is None
True
>>> print(CodeBlock(changed))
X7.5

```

If you change only the address, the value is the same, so its spelling still applies.
The library keeps it.

```pycon
>>> from gcode import WordType

>>> changed = word.replace(word_type=WordType.Y)
>>> changed.raw_value
'05'
>>> print(CodeBlock(changed))
Y05

```

To write a packed value by hand, pass a string. The library takes it as the spelling.

```pycon
>>> from gcode import Word

>>> word = Word(WordType.P, "020060")
>>> word.value
Decimal('20060')
>>> word.raw_value
'020060'

```

## Spelling is not identity

Two words with the same quantity are equal, and they hash the same. `X05` and `X5` are
the same position on the machine, and the library agrees.

```pycon
>>> Word(WordType.X, "05") == Word(WordType.X, "5")
True

```

The spelling controls the output. It does not control comparison.

## What this buys you

The exporter does not rewrite a number. Each of these survives a round trip exactly:

```pycon
>>> for source in ["G01 X05", "X.5", "X+5", "X1e2", "X1.50", "X-0.050"]:
...     print(str(CodeBlock.from_string(source)) == source, source)
...
True G01 X05
True X.5
True X+5
True X1e2
True X1.50
True X-0.050

```

This matters for a review. If you change one feed rate in a 20 000-line program, the
difference must show one line. A library that normalises numbers shows 20 000 changed
lines, and the real change hides among them.

## The quantity is still a quantity

The text is only for output. The value stays a {py:class}`~decimal.Decimal`, and you
calculate with it.

```pycon
>>> block = CodeBlock.from_string("X10.5")
>>> block[0].value * 2
Decimal('21.0')

```

`Decimal` and not `float`, because a machine position must be exact:

```pycon
>>> block = CodeBlock.from_string("X0.1 Y0.2")
>>> block[0].value + block[1].value
Decimal('0.3')
>>> 0.1 + 0.2
0.30000000000000004

```
