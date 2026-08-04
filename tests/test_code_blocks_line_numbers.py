from gcode_py.code_block.code_block import CodeBlock
from gcode_py.code_block.word import WordType


def test_code_block_equality_ignores_line_numbers():
    """Two blocks with same instruction but different line numbers should be equal."""
    block1 = CodeBlock.from_string("N10 G1 X50 F1000")
    block2 = CodeBlock.from_string("N20 G1 X50 F1000")
    block3 = CodeBlock.from_string("G1 X50 F1000")

    assert block1 == block2
    assert block1 == block3
    assert block2 == block3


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
