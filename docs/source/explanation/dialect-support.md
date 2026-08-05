# Dialect support

There is no single G-code. Every controller reads a different language. This page says
what the parser reads today, and how a program that fails becomes a test.

## The invariant

The library has one rule that every dialect test checks:

> A program that goes in must come out unchanged.

This is a stronger rule than "the parser accepts the file". A parser can accept a file
and still destroy it, because it writes the values back in a different form. The round
trip catches that. It is the test that finds the class of fault that this library cares
about most: a value whose exact bytes carry meaning, silently normalised.

The tests keep one real program for each controller. The programs come from real
post-processors.

| Fixture | Controller |
| --- | --- |
| `fanuc_mill.nc` | Fanuc, milling |
| `fanuc_lathe_threading.nc` | Fanuc, lathe with `G76` threading |
| `haas_mill.nc` | Haas |
| `grbl_contour.nc`, `grbl_probe.nc` | Grbl |
| `linuxcnc_rs274.nc` | LinuxCNC |
| `marlin_print.nc` | Marlin |

The fixtures test **syntax**, not machining. Do not repair a toolpath in a fixture
because it would cut air. The file is there for its bytes.

## What does not parse yet

These constructions fail the round trip today. Each one has a program in
`tests/fixtures/dialects/known_gaps/`.

| Construction | Example | Why it matters |
| --- | --- | --- |
| Parenthesis comments | `G0 X1 (rapid)` | Fanuc, Haas, LinuxCNC and Grbl all use them |
| Grbl settings | `$110=500`, `$H` | Grbl configuration files |
| LinuxCNC subroutines | `o100 sub` | Any program with a subroutine |
| LinuxCNC parameters | `#1 = 5` | Parametric programs |
| LinuxCNC expressions | `X[1+2]` | Parametric programs |
| Siemens R-parameters | `R1=5` | Siemens programs |
| Marlin comment spacing | `;LAYER:0` becomes `; LAYER:0` | Slicer tags that a tool reads back |

Parenthesis comments are the largest gap. Most shop-floor files use them, so most
shop-floor files do not round trip yet.

The last row is a different kind of fault. The program parses, and the meaning
survives, but the exporter re-spaces the comment. A human does not care. A slicer that
reads its own tag back does.

## Why a gap is visible and not hidden

A missing feature could sit in an issue tracker. Instead it sits in the test suite, as
a program that is expected to fail.

`pytest.mark.xfail(strict=True)` does two things at the same time:

- The suite stays green while the gap is open. A known gap is not noise.
- When somebody repairs the parser, the expected failure becomes a **failure**. The
  suite then demands that the fixture moves back to the supported set.

A gap therefore cannot be fixed quietly, and it cannot be forgotten.

## How a failing program becomes a test

This is the intake path for a bug. A report without a program cannot become a test, so
the program is the first thing that we need.

```{seealso}
[How to report a program that fails](../how-to/report-a-broken-program.md) gives the
steps as a recipe. This page gives the reasons behind them.
```

1. **Open an issue, and attach the G-code file.** The file is the report. A description
   of the fault is not enough, because the fault is in the bytes.
2. **Put the file in `tests/fixtures/dialects/` as `<name>.nc`.** Give it a name that
   says which controller made it.
3. **Run `uv run pytest`.** If the program survives the round trip, the parser is not
   the problem. Look elsewhere.
4. **If the test fails, move the file to `tests/fixtures/dialects/known_gaps/`.**
5. **Add one line to `GAP_REASONS` in `tests/test_dialects.py`.** Say what the parser
   cannot read. One sentence is enough.
6. **Repair the parser.** The expected failure turns into a failure, which tells you to
   move the file out of `known_gaps/`.

## When the output should differ

Sometimes the output must not equal the input. The library normalises whitespace on
purpose, for example.

For that case, put a file named `<name>.expected` next to the fixture. It holds the
exact output that the library should produce. The test then compares against that file
instead of the input.

Use this only for a change that you chose. A `.expected` file that hides a fault
defeats the whole test.
