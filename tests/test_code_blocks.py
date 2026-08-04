from decimal import Decimal

from gcode_py.code_block import CodeBlock, CommandType, Point, Word, WordType


def test_code_block_is_g_command():
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.is_movement


def test_code_block_is_m_command():
    line = "N10 M3 S1000 ; Spindle on, clockwise"
    block = CodeBlock.from_string(line)

    assert block.is_setting


def test_code_block_has_original_line_number():
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.original_line_number == 10


def test_code_block_has_no_original_line_number():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.original_line_number is None


def test_code_block_g_command_has_value():
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.feed_rate == 1000


def test_code_block_m_command_has_value():
    line = "N10 M3 S1000 ; Spindle on, clockwise"
    block = CodeBlock.from_string(line)

    assert block.spindle_speed == 1000


def test_code_block_creation_m_command_with_spindle_on_and_comment():
    # "N10 M3 S1000 ; Spindle on, clockwise"
    block = CodeBlock(
        Word(WordType.LINE_NUMBER, "10"),
        Word(CommandType.M, "3"),
        Word(WordType.S, "1000"),
        Word(WordType.COMMENT, "Spindle on, clockwise"),
    )

    assert block.original_line_number == 10
    assert block.is_setting
    assert block.spindle_speed == 1000
    assert block.string_comment == "Spindle on, clockwise"


def test_code_block_creation_g_command_with_feed_rate_and_comment():
    # N10 G1 X50 F1000 ; Feed move 50mm along X axis
    block = CodeBlock(
        Word(WordType.LINE_NUMBER, "10"),
        Word(CommandType.G, "01"),
        Word(WordType.X, "50"),
        Word(WordType.F, "1000"),
        Word(WordType.COMMENT, "Feed move 50mm along X axis"),
    )

    assert block.original_line_number == 10
    assert block.is_movement
    assert block.position == Point(x=Decimal(50), y=None, z=None)
    assert block.feed_rate == 1000
    assert block.string_comment == "Feed move 50mm along X axis"


def test_code_block_to_string():
    """CodeBlock str() should return instruction without line number."""
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert str(block) == "G1 X50 F1000 ; Feed move 50mm along X axis"
    assert block.original_line_number == 10


def test_code_block_get_first_word():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    first_word = block[0]

    assert first_word.word_type == CommandType.G
    assert first_word.value == Decimal(1)


def test_code_block_equality_different_instructions_not_equal():
    """Blocks with different instructions should not be equal."""
    block1 = CodeBlock.from_string("N10 G1 X50 F1000")
    block2 = CodeBlock.from_string("N10 G1 X100 F1000")

    assert block1 != block2


def test_code_block_hash_matches_equality():
    """Equal blocks must hash equal, so line numbers stay out of the hash."""
    block1 = CodeBlock.from_string("N10 G1 X50 F1000")
    block2 = CodeBlock.from_string("N99 G1 X50 F1000")

    assert block1 == block2
    assert hash(block1) == hash(block2)


def test_code_block_usable_in_sets_and_dicts():
    """Blocks are value objects, so they work as set members and dict keys."""
    block1 = CodeBlock.from_string("N10 G21")
    block2 = CodeBlock.from_string("N20 G21")
    block3 = CodeBlock.from_string("G90")

    assert len({block1, block2, block3}) == 2
    assert {block1: "units"}[block2] == "units"


def test_code_block_parses_program_marker():
    """A bare % is a program start/end marker, not a parse error."""
    block = CodeBlock.from_string("%")

    assert block.is_program_marker
    assert str(block) == "%"


def test_code_block_program_marker_preserves_trailing_text():
    """Some posts append text to the marker; it must not be silently dropped."""
    block = CodeBlock.from_string("%O1000")

    assert block.is_program_marker
    assert str(block) == "%O1000"


def test_code_block_parses_program_number():
    """O words carry the program number."""
    block = CodeBlock.from_string("O1000")

    assert block.program_number == Decimal(1000)
    assert not block.is_program_marker
    assert str(block) == "O1000"


def test_code_block_without_program_number():
    block = CodeBlock.from_string("G21")

    assert block.program_number is None
    assert not block.is_program_marker
