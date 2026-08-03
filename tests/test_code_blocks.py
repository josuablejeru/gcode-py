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
    line = "N10 G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    print(f"Block: {block}")

    assert str(block) == line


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

    assert block.string_comment == None


def test_code_block_get_first_word():
    line = "G1 X50 F1000 ; Feed move 50mm along X axis"
    block = CodeBlock.from_string(line)

    first_word = block[0]

    assert first_word.word_type == CommandType.G
    assert first_word.value == Decimal(1)
