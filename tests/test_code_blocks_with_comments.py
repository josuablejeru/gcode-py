from gcode_py.code_block.code_block import CodeBlock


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
