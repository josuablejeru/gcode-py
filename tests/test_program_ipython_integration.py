import pytest
from IPython.core.interactiveshell import InteractiveShell

from gcode_py import CodeBlock, Program
from gcode_py.ipython.render import MAX_DISPLAYED_BLOCKS


def make_program(block_count: int, name: str = "demo") -> Program:
    """Build a program of `block_count` distinct, one-word blocks."""
    return Program(name, [CodeBlock.from_string(f"G1 X{index}") for index in range(block_count)])


@pytest.fixture(scope="session")
def ipython_shell() -> InteractiveShell:
    return InteractiveShell.instance()


def test_ipython_uses_html_representation(ipython_shell: InteractiveShell) -> None:
    program = make_program(3)

    data, _ = ipython_shell.display_formatter.format(program)

    assert "text/plain" in data
    assert "text/html" in data
    assert "demo" in data["text/html"]


def test_repr_html_renders_every_block_in_order() -> None:
    program = make_program(MAX_DISPLAYED_BLOCKS)

    html = program._repr_html_()

    positions = [html.index(f"G1 X{index}") for index in range(MAX_DISPLAYED_BLOCKS)]
    assert positions == sorted(positions)
    assert "more blocks" not in html


def test_repr_html_of_empty_program() -> None:
    html = make_program(0, name="empty")._repr_html_()

    assert "empty" in html


@pytest.mark.parametrize(
    ("block_count", "should_truncate"),
    [
        (MAX_DISPLAYED_BLOCKS - 1, False),
        (MAX_DISPLAYED_BLOCKS, False),
        (MAX_DISPLAYED_BLOCKS + 1, True),
    ],
)
def test_repr_html_truncation_boundary(block_count: int, should_truncate: bool) -> None:
    program = make_program(block_count)

    html = program._repr_html_()

    assert ("more blocks" in html) is should_truncate
    # Whether or not it truncates, everything up to the limit stays visible. Without
    # this, an implementation rendering no blocks at all would pass the notice check.
    for index in range(min(block_count, MAX_DISPLAYED_BLOCKS)):
        assert f"G1 X{index}" in html


def test_repr_html_reports_how_many_blocks_are_hidden() -> None:
    hidden = 15
    program = make_program(MAX_DISPLAYED_BLOCKS + hidden)

    html = program._repr_html_()

    assert f"{hidden} more blocks" in html


def test_repr_html_escapes_interpolated_values() -> None:
    """Values are escaped; the template's own tags are not.

    Both halves matter. Escaping too little lets a comment inject markup; escaping
    too much turns the whole repr into inert text that renders as literal tags.
    """
    program = Program("<script>x</script>", [CodeBlock.from_string("G1 X1 ; a < b & c")])

    html = program._repr_html_()

    assert "<script>x</script>" not in html
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "a &lt; b &amp; c" in html
    assert "<h3>" in html
    assert "<pre>" in html
