# Reference

This part describes the API. Sphinx generates it from the source, so it always matches
the code.

The package exports six names:

```pycon
>>> import gcode
>>> sorted(gcode.__all__)
['CodeBlock', 'CommandType', 'Point', 'Program', 'Word', 'WordType']

```

## Program

```{eval-rst}
.. autoclass:: gcode.Program
   :members:
   :special-members: __init__, __getitem__, __setitem__, __delitem__, __len__, __add__, __eq__, __str__
   :show-inheritance:
```

## CodeBlock

```{eval-rst}
.. autoclass:: gcode.CodeBlock
   :members:
   :special-members: __init__, __getitem__, __len__, __iter__, __eq__, __hash__, __str__
```

## Word

```{eval-rst}
.. autoclass:: gcode.Word
   :members:
   :special-members: __init__, __eq__, __hash__, __str__
```

## WordType

```{eval-rst}
.. autoclass:: gcode.WordType
   :members:
   :undoc-members:
```

## CommandType

```{eval-rst}
.. autoclass:: gcode.CommandType
   :members:
   :undoc-members:
```

## Point

```{eval-rst}
.. autoclass:: gcode.Point
   :members:
```

## Rendering for IPython

These functions build the HTML that a notebook shows. You do not call them directly.
{py:class}`~gcode.Program` calls them.

```{eval-rst}
.. automodule:: gcode.ipython.render
   :members:
```
