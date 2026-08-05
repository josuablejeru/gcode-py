# gcode-py

A Python data model for G-code.

G-code is text. This library makes it an object. You index it, you slice it, you filter
it and you change it with usual Python operations. Then you write it back.

The library makes G-code scriptable from a plain Python script or a Jupyter notebook.

```pycon
>>> from decimal import Decimal
>>> from gcode import Program, WordType

>>> program = Program.from_string("part", "N10 G21\nN20 G1 X50 F1000\nN30 M30")
>>> program[1] = program[1].replace_value(WordType.F, Decimal(2000))
>>> print(program.to_string())
N10 G21
N20 G1 X50 F2000
N30 M30

```

## About this documentation

This documentation follows two standards. One controls the **structure**. The other
controls the **language**. Together they make each page easy to find and easy to read.

### The structure: the Divio system

The [Divio documentation system](https://docs.divio.com/documentation-system/) says
that there are four kinds of documentation. Each kind answers a different question. A
page that mixes them helps nobody, so each part here stays separate.

| Part | Purpose | Read it when |
| --- | --- | --- |
| [Tutorial](tutorial/index.md) | A lesson. You learn the library. | You are new here. |
| [How-to guides](how-to/index.md) | A recipe for one task. | You know the library, and you have a job to do. |
| [Reference](reference/index.md) | A description of the API. | You need the exact behaviour of a class. |
| [Explanation](explanation/index.md) | The reasons behind the design. | You want to know why the library works like this. |

The difference between a tutorial and a how-to guide is the most important one. A
tutorial teaches a beginner, so it gives one path and no choices. A how-to guide helps
a person who already works, so it gives the shortest answer to one question.

Start with the tutorial. It has one path for Python developers and one path for
machinists.

### The language: ASD-STE100

The pages use [ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/).
This is a controlled language. The aerospace industry wrote it for maintenance manuals,
where a sentence with two meanings becomes a danger.

The rules that you see on every page:

- One word has one meaning. The documentation says "change", and never "modify",
  "alter" or "adjust" for the same action.
- A sentence gives one instruction.
- The voice is active. "The parser drops empty lines", and not "empty lines are
  dropped".
- The tense is present.
- A sentence is short. A procedure keeps to 20 words, and a description to 25.

Technical names stay as they are. "G-code", "block", "word", "feed rate" and
"post-processor" are the correct terms, so the pages use them.

Why a CNC library needs this: the readers work in workshops in many countries, and
English is a second language for many of them. A wrong feed rate breaks a tool. Plain
sentences remove one cause of that.

### The code samples are tests

Every sample on these pages is a doctest. The test suite runs them:

```console
$ uv run pytest
```

A sample that stops matching the library therefore fails the build. The documentation
cannot go out of date without somebody noticing.

## Tell me how you use the library

```{important}
Please get in contact. I want to know what you build with this.
```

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

A fault is different. It goes to the issue tracker, with the program that shows it. See
[How to report a program that fails](how-to/report-a-broken-program.md).

```{toctree}
:maxdepth: 2
:hidden:

tutorial/index
how-to/index
reference/index
explanation/index
```
