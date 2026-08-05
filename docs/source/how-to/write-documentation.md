# How to write documentation

This guide is for a contributor. It gives the rules that a pull request must meet.

The documentation follows two standards. The
[Divio system](https://docs.divio.com/documentation-system/) controls the structure.
[ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) controls the
language. The [About section](../index.md) says why.

## Step 1: choose the part

A page has one purpose. Find the purpose of your text, and then find its part.

| Your text | The part | The folder |
| --- | --- | --- |
| Teaches a beginner, one path, no choices | Tutorial | `docs/source/tutorial/` |
| Answers one question for a person who works | How-to guide | `docs/source/how-to/` |
| Describes what a class does | Reference | the docstring in `gcode/` |
| Gives a reason for a design | Explanation | `docs/source/explanation/` |

Two mistakes are common:

- **A how-to guide that teaches.** The reader already works. Give the recipe, and link
  to the tutorial.
- **A tutorial that lists options.** A beginner cannot choose. Give one path.

```{important}
Do not write a reference page by hand. Sphinx generates the reference from the
docstrings with autodoc. For an API change, change the docstring in `gcode/`.
```

## Step 2: write in Simplified Technical English

ASD-STE100 is a controlled language. The aerospace industry wrote it for maintenance
manuals, where a sentence with two meanings becomes a danger. The readers of this
library work in workshops in many countries.

Follow these rules:

| Rule | Wrong | Right |
| --- | --- | --- |
| One word has one meaning | "modify", "alter", "adjust" | "change", everywhere |
| One instruction in a sentence | "Open the file and change the feed rate." | "Open the file. Change the feed rate." |
| Active voice | "Empty lines are dropped." | "The parser drops empty lines." |
| Present tense | "The method will return a block." | "The method returns a block." |
| Short sentences | 40 words | 20 for a procedure, 25 for a description |
| No `-ing` in a heading | "Parsing a file" | "How to parse a file" |

Keep the technical names. "G-code", "block", "word", "feed rate", "spindle" and
"post-processor" are the correct terms. Do not replace them with a simpler word.

## Step 3: make the sample a test

Every code sample is a doctest. The test suite runs it:

```console
$ uv run pytest
```

A sample that stops matching the library fails the build. This is the reason to write
a sample as a doctest, and not as a plain code block.

Write the sample in a `pycon` block, with the real output below the input:

````text
```pycon
>>> from gcode import CodeBlock
>>> print(CodeBlock.from_string("N010 G1 X50"))
G1 X50

```
````

```{warning}
Put a **blank line before the closing fence**. Without it, doctest reads the fence as
part of the expected output, and the sample fails.
```

A sample with more than one line keeps its trailing `...` line. That line closes the
example. Without it, doctest gives the output of the loop to the next sample.

````text
```pycon
>>> from gcode import Program
>>> program = Program.from_string("part", "G1 X5 F100\nG1 X9 F200")
>>> for block in program:
...     print(block.feed_rate)
...
100
200

```
````

Both samples on this page are real doctests, and the suite runs them. A guide about
testable samples must hold to its own rule.

```{warning}
Do not run `ruff format` on a Markdown file. The formatter strips that trailing `...`,
and every multi-line sample then fails. `pyproject.toml` excludes `*.md` for this
reason. Do not remove the exclusion.
```

Never paste an output that you did not see. Run the sample, and copy the real answer.

## Step 4: build and read the page

```console
$ uv sync --group docs
$ make -C docs serve
```

The documentation is then on <http://127.0.0.1:8000/>.

Check the whole build before you open a pull request. The `-W` option turns a warning,
such as a broken link, into an error. The CI uses the same option.

```console
$ uv run pytest
$ uv run sphinx-build -W -b html docs/source docs/build/html
```

## A change of behaviour changes a page

A pull request that changes what the library does must change the documentation in the
same pull request. Ask these questions:

- Does a tutorial step still give the output that it shows?
- Does a how-to guide still give the shortest answer?
- Does the docstring still describe the behaviour? Autodoc publishes it.
- Does an explanation page still hold? A reason can go out of date.

The doctests catch a sample that gives the wrong output. They cannot catch a page that
describes the wrong behaviour in prose. That part is your work.
