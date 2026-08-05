# What this changes

<!-- One or two sentences. Say what the pull request does, and not how it does it. -->

Closes #

## Type of change

<!-- Keep the line that applies. Delete the others. -->

- [ ] A fix for a parser fault
- [ ] Support for a new dialect or construction
- [ ] A new feature
- [ ] A documentation change
- [ ] A refactor, with no change of behaviour

---

## A fix needs a G-code fixture

**Skip this part only for a documentation change or a refactor.**

The library has one rule: a program that goes in must come out unchanged. A fix without
a real program is a fix that nobody can defend. The next refactor breaks it again, and
no test says so.

- [ ] I added the G-code that showed the fault to `tests/fixtures/dialects/` as
      `<controller>_<what>.nc`.
- [ ] The fixture is a **real** program, from a machine or a post-processor. It is not
      a line that I wrote for the test.
- [ ] The fixture keeps the exact spacing and the exact spelling of every value. I did
      not tidy it.
- [ ] The fixture tests syntax, and I did not repair the toolpath. A fixture may cut
      air. It is there for its bytes.
- [ ] I have the right to share this G-code, and it holds no secret of an employer or
      a customer.

If the fix closes a known gap, the fixture moves **out** of `known_gaps/`:

- [ ] I moved the file from `tests/fixtures/dialects/known_gaps/` to
      `tests/fixtures/dialects/`.
- [ ] I removed its line from `GAP_REASONS` in `tests/test_dialects.py`.

If you found a new gap that this pull request does not close:

- [ ] I put the file in `known_gaps/`, and I added one line to `GAP_REASONS` that says
      what the parser cannot read.

If the output must differ from the input on purpose:

- [ ] I added a `<name>.expected` file with the exact output, and I say below why the
      difference is correct.

<!-- Why is the difference correct? -->

## Nothing else broke

The round trip is the test that catches a silent fault. A change that normalises a
value passes its own test and damages every other dialect.

- [ ] `uv run pytest` passes. Every dialect fixture still round-trips.
- [ ] `uv run ruff check . && uv run ruff format --check .` passes.
- [ ] `uv run mypy gcode` passes.

<!--
Paste the last line of the test run:

    163 passed, 6 skipped, 7 xfailed
-->

---

## Documentation

**Every change of behaviour changes a page.** The documentation follows two standards.
Read [How to write documentation](https://josuablejeru.github.io/gcode-py/how-to/write-documentation.html)
before you write.

### The structure: the Divio system

A page has one purpose. Put your text in the part that fits it:

| Part | Purpose |
| --- | --- |
| Tutorial | A lesson for a beginner. One path, and no choices. |
| How-to guide | A recipe for one task. The reader already works. |
| Reference | A description of the API. Autodoc generates it from the docstrings. |
| Explanation | The reasons behind the design. |

- [ ] My text is in the part that fits its purpose.
- [ ] I did not mix two purposes on one page. A how-to guide does not teach, and a
      tutorial does not list options.
- [ ] I changed the docstring, and not the reference page, for an API change. Sphinx
      generates the reference.

### The language: ASD-STE100

The pages use [Simplified Technical English](https://www.asd-ste100.org/). The readers
work in workshops in many countries, and English is a second language for many of them.

- [ ] One word has one meaning. I use "change" everywhere, and not "modify", "alter"
      or "adjust" for the same action.
- [ ] Each sentence gives one instruction.
- [ ] The voice is active. "The parser drops empty lines", and not "empty lines are
      dropped".
- [ ] The tense is present.
- [ ] The sentences are short: 20 words for a procedure, 25 for a description.
- [ ] A heading has no `-ing` word. "How to parse a file", and not "Parsing a file".
- [ ] I kept the technical names. "G-code", "block", "word" and "feed rate" are the
      correct terms.

### The samples are tests

Every code sample is a doctest, and `uv run pytest` runs it. A sample that stops
matching the library fails the build.

- [ ] My samples run, and their output is the real output.
- [ ] Each fenced block has a **blank line before the closing fence**. Without it,
      doctest reads the fence as part of the expected output, and the sample fails.
- [ ] A multi-line sample keeps its trailing `...` line. That line closes the example.

> [!WARNING]
> Do not run `ruff format` on a Markdown file. It strips the trailing `...`, and every
> multi-line sample fails. `pyproject.toml` excludes `*.md` for this reason.
