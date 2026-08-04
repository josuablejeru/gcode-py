"""End-to-end round-trip tests, one fixture per controller dialect.

The fixtures in ``tests/fixtures/dialects`` are whole G-code programs as real posts
emit them. They exist to cover *syntax*, not machining correctness -- do not "fix" a
toolpath because it would cut air.

The invariant is that parsing and exporting a program returns it unchanged. That is
what catches the class of bug this library keeps hitting: values whose exact bytes
carry meaning (``T0101``, ``G76 P020060``, ``O00001``) being silently normalised.

Reporting a bug, and fixing it:

1. Drop the offending program into ``tests/fixtures/dialects`` as ``<name>.nc``.
2. Run the suite. If it round-trips, the bug is elsewhere.
3. If it fails, move the file to ``known_gaps/`` and add a line to ``GAP_REASONS``.
   It is now an expected failure, so the suite stays green while the gap is visible.
4. Fix the parser. ``xfail(strict=True)`` turns the pass into a *failure*, which is
   the reminder to move the fixture back out of ``known_gaps/``.

A fixture whose output should legitimately differ from its input -- normalisation we
have chosen, not a bug -- gets a ``<name>.expected`` sibling holding the exact output.
"""

from pathlib import Path

import pytest

from gcode_py.program import Program

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "dialects"

SUPPORTED = sorted(FIXTURE_DIR.glob("*.nc"))
KNOWN_GAPS = sorted((FIXTURE_DIR / "known_gaps").glob("*.nc"))

#: Why each known gap cannot round-trip yet. Keyed by fixture stem.
GAP_REASONS = {
    "paren_comment": "( ... ) comments are not parsed; blocks Fanuc, Haas, LinuxCNC and Grbl",
    "grbl_dollar_setting": "$ settings and $H homing are not parsed",
    "linuxcnc_subroutine": "o-word subroutines are not parsed",
    "linuxcnc_variable": "# parameters are not parsed",
    "linuxcnc_expression": "[ ... ] expressions are not parsed",
    "siemens_assignment": "R-parameter assignments (R1=5) are not parsed",
    "marlin_slicer_comment": "comment text is re-spaced, so ;LAYER:0 exports as ; LAYER:0",
}


def _read(path: Path) -> str:
    """Fixture files end with a newline; to_string() does not emit one."""
    return path.read_text().rstrip("\n")


def _expected_output(fixture: Path) -> str:
    """The output a fixture should produce: its own text unless a golden overrides it."""
    golden = fixture.with_suffix(".expected")
    return _read(golden) if golden.exists() else _read(fixture)


def _gap_params() -> list[object]:
    return [
        pytest.param(
            fixture,
            marks=pytest.mark.xfail(
                strict=True,
                reason=GAP_REASONS.get(fixture.stem, "unsupported dialect construct"),
            ),
        )
        for fixture in KNOWN_GAPS
    ]


def _ids(fixtures: list[Path]) -> list[str]:
    return [fixture.stem for fixture in fixtures]


def test_fixtures_are_discovered():
    """A typo in the fixture path would make every test below vacuously pass."""
    assert SUPPORTED, f"no dialect fixtures found in {FIXTURE_DIR}"
    assert KNOWN_GAPS, f"no known-gap fixtures found in {FIXTURE_DIR / 'known_gaps'}"


@pytest.mark.parametrize("fixture", SUPPORTED, ids=_ids(SUPPORTED))
def test_dialect_program_roundtrips(fixture: Path):
    """Parse and export must return the program unchanged."""
    source = _read(fixture)

    program = Program.from_string(name=fixture.stem, data=source)

    assert program.to_string() == _expected_output(fixture)


@pytest.mark.parametrize("fixture", _gap_params(), ids=_ids(KNOWN_GAPS))
def test_known_gap_does_not_roundtrip_yet(fixture: Path):
    """Expected failures. When one passes, delete its entry and move the fixture."""
    source = _read(fixture)

    assert Program.from_string(name=fixture.stem, data=source).to_string() == source


@pytest.mark.parametrize("fixture", SUPPORTED + KNOWN_GAPS, ids=_ids(SUPPORTED + KNOWN_GAPS))
def test_export_is_idempotent(fixture: Path):
    """Exporting twice must not drift further.

    This holds even for messy input a fixture cannot round-trip byte for byte, so it
    is the invariant that makes dropping in a user's file safe.
    """
    source = _read(fixture)
    try:
        once = Program.from_string(name=fixture.stem, data=source).to_string()
    except ValueError as exc:
        pytest.skip(f"does not parse yet: {exc}")
    else:
        assert Program.from_string(name=fixture.stem, data=once).to_string() == once


@pytest.mark.parametrize("fixture", SUPPORTED, ids=_ids(SUPPORTED))
def test_dialect_program_is_not_empty(fixture: Path):
    """Guards against a fixture that silently parses to nothing."""
    program = Program.from_string(name=fixture.stem, data=_read(fixture))

    assert len(program) > 0
