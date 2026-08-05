# How to contribute

Thank you for your help. This page is short. The full guides are in the documentation.

## The one rule

**A program that goes in must come out unchanged.**

Every dialect test checks that rule. It is stronger than "the parser accepts the file",
because a parser can accept a file and still destroy it. A value whose exact bytes
carry meaning — `T0101`, `G76 P020060`, `O00001` — must never come back normalised.

## A fault needs a G-code file

A description of a fault cannot become a test. The G-code can.

Open an issue with one of the forms, and attach the program:

- **Bug report** — the library reads your program, and it damages it.
- **Dialect support** — the library cannot read a construction at all.
- **Documentation** — a page is wrong, unclear or missing.

Your file becomes a fixture in `tests/fixtures/dialects/`. If it fails, it moves to
`known_gaps/` with one line in `GAP_REASONS`, and it stays visible until somebody
closes the gap.

Read [How to report a program that fails](https://josuablejeru.github.io/gcode-py/how-to/report-a-broken-program.html)
for the whole path.

> [!IMPORTANT]
> Check that you may share the file. A production program can hold the geometry of a
> customer part. Cut it down first.

## A fix needs the fixture in the same pull request

A fix without a real program is a fix that nobody can defend. The next refactor breaks
it again, and no test says so.

The pull request template lists every check. The important ones:

- The fixture is a **real** program, from a machine or a post-processor.
- It keeps the exact spacing and the exact spelling of every value.
- It tests syntax. Do not repair a toolpath. A fixture may cut air.
- `uv run pytest` passes, so every **other** dialect still round-trips.

## Documentation follows two standards

The **structure** follows the [Divio system](https://docs.divio.com/documentation-system/):
a page is a tutorial, a how-to guide, a reference page or an explanation, and never two
of them.

The **language** follows [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/):
one meaning for each word, one instruction for each sentence, active voice, present
tense, short sentences.

Every code sample is a doctest, and `uv run pytest` runs it. A sample that stops
matching the library fails the build.

Read [How to write documentation](https://josuablejeru.github.io/gcode-py/how-to/write-documentation.html)
before you write.

## The commands

```console
$ uv sync --group docs        # install everything
$ uv run pytest               # tests and doctests
$ uv run ruff check .         # lint
$ uv run ruff format .        # format
$ uv run mypy gcode           # types
$ make -C docs serve          # build the documentation, and read it
```
