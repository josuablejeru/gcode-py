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


def test_code_block_has_line_number():
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.line_number == 10


def test_code_block_has_no_line_number():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.line_number is None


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

    assert block.line_number == 10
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

    assert block.line_number == 10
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


def test_code_block_parsing_with_comment_and_whitespace():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.string_comment == "Feed move 50mm along X axis"


def test_code_block_parsing_with_comment_without_whitespace():
    line = "G1 X50 F1000 ;Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    assert block.string_comment == "Feed move 50mm along X axis"


def test_code_block_parsing_with_no_comment():
    line = "G1 X50 F1000"
    block = CodeBlock.from_string(line)

    assert block.string_comment is None


def test_code_block_parsing_with_only_comment_with_whitespace():
    line = "; This is a comment line"
    block = CodeBlock.from_string(line)

    assert block.string_comment == "This is a comment line"


def test_code_block_parsing_with_only_comment_without_whitespace():
    line = ";This is a comment line"
    block = CodeBlock.from_string(line)

    assert block.string_comment == "This is a comment line"


def test_code_block_parsing_with_comment_without_value():
    line = ";"
    block = CodeBlock.from_string(line)

    assert block.string_comment is None


def test_code_block_get_first_word():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    first_word = block[0]

    assert first_word.word_type == CommandType.G
    assert first_word.value == Decimal(1)


def test_code_block_equality_ignores_line_numbers():
    """Two blocks with same instruction but different line numbers should be equal."""
    block1 = CodeBlock.from_string("N10 G1 X50 F1000")
    block2 = CodeBlock.from_string("N20 G1 X50 F1000")
    block3 = CodeBlock.from_string("G1 X50 F1000")

    assert block1 == block2
    assert block1 == block3
    assert block2 == block3


def test_code_block_equality_different_instructions_not_equal():
    """Blocks with different instructions should not be equal."""
    block1 = CodeBlock.from_string("N10 G1 X50 F1000")
    block2 = CodeBlock.from_string("N10 G1 X100 F1000")

    assert block1 != block2


def test_code_block_original_line_number_preserved():
    """Original line number should be accessible as metadata."""
    block = CodeBlock.from_string("N10 G1 X50 F1000")

    assert block.original_line_number == 10


def test_code_block_no_original_line_number():
    """Block without line number should have None as original_line_number."""
    block = CodeBlock.from_string("G1 X50 F1000")

    assert block.original_line_number is None


def test_code_block_instruction_property():
    """Instruction property should return words without line number."""
    block = CodeBlock.from_string("N10 G1 X50 F1000")

    instruction = block.instruction

    assert len(instruction) == 3
    assert all(w.word_type != WordType.LINE_NUMBER for w in instruction)


def test_code_block_str_excludes_line_number():
    """String representation should not include line number."""
    block = CodeBlock.from_string("N10 G1 X50 F1000")

    result = str(block)

    assert not result.startswith("N")
    assert "G1" in result
    assert "X50" in result
