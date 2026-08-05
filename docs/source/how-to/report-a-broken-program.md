# How to report a program that fails

The library has one rule: **a program that goes in must come out unchanged.** Every
report starts from that rule, and every report needs the program itself.

```{important}
A description of a fault cannot become a test. The G-code can. Always attach the
program, even when the fault looks obvious.
```

## Step 1: check that the fault is real

Run the round trip on your file. If the two strings are equal, the parser is not the
problem.

```pycon
>>> from gcode import Program

>>> text = "N10 G21\nN20 G1 X50 F1000\nN30 M30"
>>> program = Program.from_string("part", text)
>>> program.to_string() == text
True

```

With a file on disk, read it first. `to_string()` does not end with a line break, so
remove the final one before you compare.

```python
from pathlib import Path
from gcode import Program

text = Path("part.nc").read_text()
program = Program.from_string("part", text)
assert program.to_string() == text.rstrip("\n")
```

## Step 2: make the program small

Cut the program until one more cut removes the fault. A short fixture says what is
wrong. A 5000-line fixture hides it.

Keep the exact spacing and the exact spelling of every value. Do not tidy the file. The
bytes are the point.

## Step 3: choose the form

| Your case | The form |
| --- | --- |
| The library reads the program, and it damages it | **Bug report** |
| The library cannot read a construction at all | **Dialect support** |

Look at the [known gaps](../explanation/dialect-support.md) first. Parenthesis
comments, Grbl `$` settings, LinuxCNC subroutines, parameters and expressions, and
Siemens R-parameters are open already. Add your program to the open issue, and do not
make a new one.

Both forms ask for the same three things:

1. The controller or the post-processor that made the program.
2. The G-code, with its original bytes.
3. What the output should be. For a round-trip fault, that is the input.

```{note}
Check that you may share the file. A production program can hold the geometry of a
customer part. Cut it down, or build a program that shows the same fault.
```

## Step 4: the program becomes a fixture

Your file goes into the test suite. This is what happens to it:

1. It goes to `tests/fixtures/dialects/` as `<controller>_<what>.nc`.
2. The suite runs. If the program round-trips, the fault is elsewhere.
3. If the test fails, the file moves to `tests/fixtures/dialects/known_gaps/`.
4. One line goes into `GAP_REASONS` in `tests/test_dialects.py`, and it says what the
   parser cannot read.

The program is now an expected failure. The suite stays green, and the gap stays
visible in the code.

When somebody repairs the parser, `xfail(strict=True)` turns the pass into a
**failure**. That failure is the instruction to move the file back to the supported
set. A gap therefore cannot be fixed quietly, and it cannot be forgotten.

## Step 5: if you send the fix as well

A fix needs the fixture in the same pull request. The pull request template lists the
checks. In short:

- Put the real program in `tests/fixtures/dialects/`.
- Move the file out of `known_gaps/`, and remove its line from `GAP_REASONS`.
- Run `uv run pytest`. Every other dialect must still round-trip.

The last point is the one that matters most. A change that normalises a value passes
its own new test and damages every other dialect at the same time. The other fixtures
are what catch that.

## When the output should differ

Sometimes the library changes a program on purpose. It normalises whitespace, for
example.

For that case, add a file named `<name>.expected` next to the fixture. It holds the
exact output that the library should produce, and the test compares against it.

Use this only for a change that you chose. A `.expected` file that hides a fault
defeats the test.
