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

    assert str(program) == (
        "N10 G21 ; Set units to millimeters\nN20 G90 ; Set to absolute positioning mode"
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
