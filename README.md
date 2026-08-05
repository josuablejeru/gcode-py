# gcode-nc

A Python data model for G-code.

G-code is text. This library makes it an object that you can index, slice, filter and
change with usual Python operations. Your editor completes the attributes. Your type
checker finds the mistakes. Your notebook shows the result.

## What the library gives you

- **You read** a program from a machine or a post-processor into Python objects.
- **You change** the program with standard sequence operations.
- **You write** the program back. The exporter keeps the exact spelling of each value.
- **You build** a new program from nothing, in a script.
- **You show** a program in Jupyter, as a formatted list of blocks.

The library has no runtime dependencies.

## Installation

```{warning}
The library is not on PyPI yet. Install it from the repository until the first
release.
```

```console
$ uv pip install git+https://github.com/josuablejeru/gcode-py
```

After the first release, this command works:

```console
$ pip install gcode-nc
```

The two names differ. You install `gcode-nc`, and you import `gcode`.

```python
import gcode
```

## Example

A program behaves like a Python list of blocks. Each block holds words.

```pycon
>>> from decimal import Decimal
>>> from gcode import Program, WordType

>>> program = Program.from_string("part", "N10 G21\nN20 G1 X50 F1000\nN30 M30")
>>> len(program)
3
>>> print(program[1])
G1 X50 F1000

```

Each block tells you what it does. You do not parse the text a second time.

```pycon
>>> print(program[1].feed_rate)
1000
>>> print(program[1].position)
Point(x=Decimal('50'), y=None, z=None)
>>> program[1].is_movement
True

```

You change a block, and you put the new block into the program.

```pycon
>>> program[1] = program[1].replace_value(WordType.F, Decimal(2000))
>>> print(program.to_string())
N10 G21
N20 G1 X50 F2000
N30 M30

```

The exporter keeps the line numbers. It also keeps the spelling of every value that you
did not change. This is important: `T0101` and `T101` are different tools, and
`P020060` and `P20060` are different threads.

## Limitations

The parser reads a subset of G-code. These constructions do not parse yet:

| Construction | Example | Effect |
| --- | --- | --- |
| Parenthesis comments | `G0 X1 (rapid)` | Blocks many Fanuc, Haas, LinuxCNC and Grbl files |
| Grbl settings | `$H`, `$110=500` | Blocks Grbl configuration files |
| LinuxCNC subroutines | `o100 sub` | Blocks subroutine files |
| LinuxCNC parameters | `#1 = 5` | Blocks parametric programs |
| LinuxCNC expressions | `X[1+2]` | Blocks parametric programs |
| Siemens R-parameters | `R1=5` | Blocks Siemens programs |
| Marlin comment spacing | `;LAYER:0` | Exports as `; LAYER:0` |

Parenthesis comments are the largest gap. Most real shop-floor files use them.

### How to report a program that fails

The tests keep one real G-code file for each controller dialect. Your report becomes
the next file.

Open an issue with the **Bug report** form when the library damages a program that it
reads. Use the **Dialect support** form when the parser cannot read a construction at
all. Both forms ask for the G-code, and both make it a required field.

> [!IMPORTANT]
> **An issue without a G-code file cannot become a test.** A description of a fault
> does not reproduce it. The bytes do. Always attach the program.

Your file goes to `tests/fixtures/dialects/`. If it fails, it moves to `known_gaps/`
with one line in `GAP_REASONS`. The suite stays green, and the gap stays visible in the
code. When somebody repairs the parser, `xfail(strict=True)` turns the pass into a
failure, which is the instruction to move the file back.

See [How to report a program that fails](https://josuablejeru.github.io/gcode-py/how-to/report-a-broken-program.html)
and [CONTRIBUTING.md](CONTRIBUTING.md).

## Tell me how you use the library

**Please get in contact. I want to know what you build with this.**

The library is young, and it grows from real work. I know which controllers I have
programs for. I do not know which ones you have, and I do not know which problem
brought you here.

Come to the [discussions](https://github.com/josuablejeru/gcode-py/discussions) and
tell me:

- **What you make.** A mill, a lathe, a printer, a plotter, a robot.
- **Which controller you drive.** Fanuc, Haas, Siemens, Heidenhain, LinuxCNC, Grbl,
  Marlin, or something else.
- **Which problem you solve.** A feed rate change across 200 programs. A check before
  a program reaches the machine. A post-processor of your own. A notebook that shows a
  toolpath. Something that I did not think of.
- **What is missing.** The thing that made you close the tab and write the script by
  hand.

This is not a support queue, and you owe me no bug report. A short note is enough.

Your note changes the work. Each answer says which dialect earns the next parser fix,
which how-to guide is missing, and whether the data model fits a job that I have never
done. A library for machines needs the people who run them.

If your work is confidential, write to <josua@blejeru.com> instead. A description of
the shape of the problem helps, and I do not need your programs.

## Documentation

The documentation follows two standards.

The **structure** follows the [Divio system](https://docs.divio.com/documentation-system/).
It has four parts, and each part answers a different question:

- **Tutorial** — a lesson for your first program. There is one path for Python
  developers and one path for machinists.
- **How-to guides** — a recipe for each task.
- **Reference** — the API, generated from the source.
- **Explanation** — why the data model looks like this.

The **language** follows [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/).
The aerospace industry wrote this standard for maintenance manuals. It keeps one
meaning for each word, one instruction for each sentence, and the active voice. The
readers of a CNC library work in many countries, and a wrong feed rate breaks a tool.

To build the documentation, run these commands:

```console
$ uv sync --group docs
$ uv run sphinx-build -b html docs/source docs/build/html
```

Every code sample in the README and in the documentation is a doctest. The normal test
run executes them:

```console
$ uv run pytest
```

If a change breaks a documented example, the test suite fails immediately.

## License

GNU LGPLv3. See [LICENSE](LICENSE).
