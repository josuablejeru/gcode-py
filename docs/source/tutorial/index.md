# Tutorial

A tutorial is a lesson. You do each step, and you see a result. The tutorial does not
show you every option. It shows you one path that works.

There are two paths. They teach the same library, but they explain different things.
Choose the path that fits you.

- **[For Python developers](for-python-developers.md)** — You know Python. You do not
  know G-code. This path explains the machine words, and it assumes that you know
  lists, loops and types.
- **[For machinists](for-machinists.md)** — You know G-code. You write little Python.
  This path explains the Python operations, and it assumes that you know feed rates,
  blocks and tool offsets.

Both paths need about 15 minutes.

## Before you start

Install the library. It is not on PyPI yet, so install it from the repository:

```console
$ uv pip install git+https://github.com/josuablejeru/gcode-py
```

The two names differ. You install `gcode-nc`, but you import `gcode`.

```pycon
>>> import gcode
>>> gcode.Program
<class 'gcode.program.Program'>

```

```{toctree}
:maxdepth: 1
:hidden:

for-python-developers
for-machinists
```
