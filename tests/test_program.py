import pytest

from gcode_py.code_block import CodeBlock
from gcode_py.program import Program


def test_program_from_string_with_length():
    test_program = """
G21          ; Set units to millimeters
G90          ; Set to absolute positioning mode
G28          ; Home all axes
G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
G0 X0 Y0     ; Rapid move to starting point (0,0)
G1 X50 F1000 ; Feed move 50mm along X axis
G1 Y50       ; Feed move 50mm along Y axis
M30          ; End of program and reset
"""

    program_repr = Program.from_string(name="demo_program", data=test_program)

    assert program_repr.name == "demo_program"
    assert len(program_repr) == 8


def test_program_from_string_get_code_line_at_index():
    test_program = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
N30 G28          ; Home all axes
N40 G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
N50 G0 X0 Y0     ; Rapid move to starting point (0,0)
N60 G1 X50 F1000 ; Feed move 50mm along X axis
N70 G1 Y50       ; Feed move 50mm along Y axis
N80 M30          ; End of program and reset
"""

    program_repr = Program.from_string(name="demo_program", data=test_program)
    code_block = CodeBlock.from_string("N60 G1 X50 F1000 ; Feed move 50mm along X axis")

    assert program_repr[5] == code_block


def test_program_iterate_over_code_blocks():
    test_program = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
N30 G28          ; Home all axes
N40 G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
N50 G0 X0 Y0     ; Rapid move to starting point (0,0)
N60 G1 X50 F1000 ; Feed move 50mm along X axis
N70 G1 Y50       ; Feed move 50mm along Y axis
N80 M30          ; End of program and reset
"""

    program = Program.from_string(name="demo_program", data=test_program)

    for block in program:
        assert isinstance(block, CodeBlock)


def test_program_export_preserves_content():
    source = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
N30 G28          ; Home all axes
N40 G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
N50 G0 X0 Y0     ; Rapid move to starting point (0,0)
N60 G1 X50 F1000 ; Feed move 50mm along X axis
N70 G1 Y50       ; Feed move 50mm along Y axis
N80 M30          ; End of program and reset
"""

    original = Program.from_string(name="demo_program", data=source)
    exported = str(original)
    reparsed = Program.from_string(name="demo_program", data=exported)

    assert reparsed == original


def test_program_exports_using_canonical_format():
    source = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
"""

    program = Program.from_string(name="demo_program", data=source)

    # str() preserves original line numbers
    assert str(program) == (
        "N10 G21 ; Set units to millimeters\nN20 G90 ; Set to absolute positioning mode"
    )
    # to_string(line_numbers=False) strips them
    assert program.to_string(line_numbers=False) == (
        "G21 ; Set units to millimeters\nG90 ; Set to absolute positioning mode"
    )


def test_program_add_two_programs_together_length():
    source1 = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
"""
    source2 = """
N30 G28          ; Home all axes
N40 G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
"""
    program1 = Program.from_string(name="demo_program1", data=source1)
    program2 = Program.from_string(name="demo_program2", data=source2)

    combined_program = program1 + program2

    assert len(combined_program) == 4


def test_program_add_two_programs_together_name():
    source1 = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
"""
    source2 = """
N30 G28          ; Home all axes
N40 G0 Z5 F500   ; Move Z up to 5mm (safe height) at 500 mm/min
"""
    program1 = Program.from_string(name="demo_program1", data=source1)
    program2 = Program.from_string(name="demo_program2", data=source2)

    combined_program = program1 + program2

    assert combined_program.name == "demo_program1+demo_program2"


def test_program_contains_existing_block_with_line_number():
    source = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
N30 G28          ; Home all axes
"""
    program = Program.from_string(name="demo_program", data=source)
    block = CodeBlock.from_string("N20 G90; Set to absolute positioning mode")

    assert block in program


def test_program_contains_block_ignoring_line_numbers():
    """Program should find blocks by instruction, ignoring line numbers."""
    source = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
N30 G28          ; Home all axes
"""
    program = Program.from_string(name="demo_program", data=source)

    block_different_line_num = CodeBlock.from_string("N99 G90; Set to absolute positioning mode")
    block_no_line_num = CodeBlock.from_string("G90; Set to absolute positioning mode")

    assert block_different_line_num in program
    assert block_no_line_num in program


def test_program_does_not_contain_missing_block():
    source = """
N10 G21          ; Set units to millimeters
N20 G90          ; Set to absolute positioning mode
"""
    program = Program.from_string(name="demo_program", data=source)
    block = CodeBlock.from_string("N99 M30 ; End of program")

    assert block not in program


def test_program_contains_with_duplicate_blocks():
    source = """
G0 X10 Y20
G1 X30 Y40
G0 X10 Y20
"""
    program = Program.from_string(name="demo_program", data=source)
    block = CodeBlock.from_string("G0 X10 Y20")

    assert block in program


def test_program_to_string_with_line_numbers():
    """Export should preserve original line numbers, not fabricate new ones."""
    source = """
G21
G90
G28
"""
    program = Program.from_string(name="test", data=source)

    # Blocks without original line numbers stay without line numbers
    result = program.to_string(line_numbers=True)

    assert result == "G21\nG90\nG28"


def test_program_to_string_method_without_line_numbers():
    source = """
G21
G90
G28
"""
    program = Program.from_string(name="test", data=source)

    result = program.to_string(line_numbers=False)

    assert result == "G21\nG90\nG28"


def test_program_to_string_method_custom_start_and_step():
    """Export should respect custom start and step when renumbering."""
    source = """
G21
G90
"""
    program = Program.from_string(name="test", data=source)

    # renumber=True uses start/step to generate new line numbers
    result = program.to_string(line_numbers=True, renumber=True, start=100, step=5)

    assert result == "N100 G21\nN105 G90"


def test_program_insert_block_updates_line_numbers_on_export():
    """Inserting a block and renumbering should assign new line numbers."""
    source = """
G21
G90
G28
"""
    program = Program.from_string(name="test", data=source)
    new_block = CodeBlock.from_string("G17")

    program.insert(1, new_block)
    # Use renumber=True to get sequential line numbers after modification
    result = program.to_string(line_numbers=True, renumber=True)

    assert result == "N10 G21\nN20 G17\nN30 G90\nN40 G28"


def test_program_pop_block():
    """Removing a block and renumbering should update line numbers."""
    source = """
G21
G90
G28
"""
    program = Program.from_string(name="test", data=source)

    removed = program.pop(1)
    # Use renumber=True to get sequential line numbers after modification
    result = program.to_string(line_numbers=True, renumber=True)

    assert str(removed) == "G90"
    assert result == "N10 G21\nN20 G28"


def test_program_equality_ignores_original_line_numbers():
    """Two programs with same instructions but different original line numbers should be equal."""
    source1 = """
N10 G21
N20 G90
"""
    source2 = """
N100 G21
N200 G90
"""
    program1 = Program.from_string(name="test", data=source1)
    program2 = Program.from_string(name="test", data=source2)

    assert program1 == program2


def test_program_str_preserves_line_numbers():
    """__str__ should preserve line numbers (lossless by default)."""
    source = """
N100 G21
N200 G90
"""
    program = Program.from_string(name="test", data=source)

    result = str(program)

    # str() preserves original line numbers
    assert result == "N100 G21\nN200 G90"


def test_program_roundtrip_preserves_original_line_numbers():
    """Parse/export should preserve original line numbers like N100, N200."""
    source = """
N100 G21
N200 G90
N300 G28
"""
    program = Program.from_string(name="test", data=source)

    # Export with line_numbers=True should preserve originals
    result = program.to_string(line_numbers=True)

    assert result == "N100 G21\nN200 G90\nN300 G28"


def test_program_roundtrip_with_renumber():
    """Renumber should override original line numbers."""
    source = """
N100 G21
N200 G90
"""
    program = Program.from_string(name="test", data=source)

    # renumber=True should generate new line numbers
    result = program.to_string(line_numbers=True, renumber=True)

    assert result == "N10 G21\nN20 G90"


def test_program_roundtrip_mixed_line_numbers():
    """Blocks with and without original line numbers should export correctly."""
    source = """
N100 G21
G90
N300 G28
"""
    program = Program.from_string(name="test", data=source)

    # Preserve originals where present, no fabrication for missing
    result = program.to_string(line_numbers=True)

    assert result == "N100 G21\nG90\nN300 G28"


def test_program_str_roundtrip_preserves_text():
    """str(program) should produce text that re-parses to equivalent output."""
    source = """
N100 G21 ; Set units
N200 G90 ; Absolute mode
N300 G28 ; Home
"""
    original = Program.from_string(name="test", data=source)

    # Round-trip through str()
    exported = str(original)
    reparsed = Program.from_string(name="test", data=exported)

    # Text output should be identical
    assert str(reparsed) == str(original)
    # And match the original format (with original line numbers)
    assert "N100" in exported
    assert "N200" in exported
    assert "N300" in exported


def test_program_insert_unnumbered_block_stays_unnumbered():
    """Inserting unnumbered block should stay unnumbered on export."""
    source = """
N10 G21
N20 G90
"""
    program = Program.from_string(name="test", data=source)
    new_block = CodeBlock.from_string("G17")

    # Insert at index 1 (between N10 and N20)
    program.insert(1, new_block)

    # Export should preserve N10, N20 and leave G17 unnumbered
    result = program.to_string(line_numbers=True)
    lines = result.split("\n")

    # Should have 3 lines
    assert len(lines) == 3
    # First should be N10
    assert lines[0] == "N10 G21"
    # Second should be unnumbered (no fabrication)
    assert lines[1] == "G17"
    # Third should be N20
    assert lines[2] == "N20 G90"


def test_program_insert_validates_type():
    """Insert should reject non-CodeBlock values."""
    source = """
G21
G90
"""
    program = Program.from_string(name="test", data=source)

    with pytest.raises(TypeError, match="Expected CodeBlock"):
        program.insert(1, "not a codeblock")  # type: ignore


def test_program_renumber_after_inserts():
    """Renumbering should assign sequential numbers after modifications."""
    source = """
N10 G21
N20 G90
N30 G28
"""
    program = Program.from_string(name="test", data=source)

    # Insert two unnumbered blocks
    program.insert(1, CodeBlock.from_string("G17"))
    program.insert(3, CodeBlock.from_string("G18"))

    # With renumber=True, all get sequential numbers
    result = program.to_string(line_numbers=True, renumber=True)
    lines = result.split("\n")

    assert lines[0] == "N10 G21"
    assert lines[1] == "N20 G17"
    assert lines[2] == "N30 G90"
    assert lines[3] == "N40 G18"
    assert lines[4] == "N50 G28"


def test_program_slice_assignment_validates_type():
    """Slice assignment should reject non-CodeBlock values."""
    import pytest

    source = """
G21
G90
G28
"""
    program = Program.from_string(name="test", data=source)

    with pytest.raises(TypeError, match="Expected CodeBlock"):
        program[0:1] = ["not a codeblock"]  # type: ignore


# Regression tests for MutableSequence inherited methods with duplicate instructions
# These test that remove/index/count work correctly when duplicate instructions
# exist at different line numbers.


def test_program_remove_with_duplicate_instructions():
    """remove() should remove the first matching instruction by equality."""
    source = """
N10 G0 X10 Y20
N20 G1 X30 Y40
N30 G0 X10 Y20
"""
    program = Program.from_string(name="test", data=source)

    # Remove the instruction G0 X10 Y20 - should remove the FIRST match (N10)
    block_to_remove = CodeBlock.from_string("G0 X10 Y20")
    program.remove(block_to_remove)

    # Should have 2 blocks left
    assert len(program) == 2
    # First block should now be N20 G1
    assert program[0].original_line_number == 20
    # Second block should be N30 G0 (the duplicate that wasn't removed)
    assert program[1].original_line_number == 30


def test_program_index_with_duplicate_instructions():
    """index() should return the first matching instruction's index."""
    source = """
N10 G0 X10 Y20
N20 G1 X30 Y40
N30 G0 X10 Y20
"""
    program = Program.from_string(name="test", data=source)

    block_to_find = CodeBlock.from_string("G0 X10 Y20")

    # Should find index 0 (first occurrence)
    assert program.index(block_to_find) == 0


def test_program_count_with_duplicate_instructions():
    """count() should count all matching instructions regardless of line numbers."""
    source = """
N10 G0 X10 Y20
N20 G1 X30 Y40
N30 G0 X10 Y20
N40 G0 X10 Y20
"""
    program = Program.from_string(name="test", data=source)

    block_to_count = CodeBlock.from_string("G0 X10 Y20")

    # Should count 3 occurrences
    assert program.count(block_to_count) == 3


def test_program_remove_by_line_number_not_supported():
    """Demonstrate that remove() cannot target a specific line-numbered block.

    This documents the current behavior: when you have duplicate instructions,
    remove() always removes the first match, not the one with the specified
    line number. Users who need to remove by line number should use del program[index]
    or program.pop(index) instead.
    """
    source = """
N10 G0 X10 Y20
N20 G0 X10 Y20
"""
    program = Program.from_string(name="test", data=source)

    # Trying to remove "N20 G0 X10 Y20" will actually remove N10 (first match)
    # because equality ignores line numbers
    block_with_n20 = CodeBlock.from_string("N20 G0 X10 Y20")
    program.remove(block_with_n20)

    # The remaining block is N20, not N10
    # This is the expected (documented) behavior: equality ignores line numbers
    assert len(program) == 1
    assert program[0].original_line_number == 20
