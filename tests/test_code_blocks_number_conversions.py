from gcode_py.code_block.code_block import CodeBlock


def test_code_blocks_number_conversions():

    code_block = CodeBlock.from_string("G1 X10.5 Y20.25 F1500 S12000 ; Move to position")
    assert code_block.feed_rate == 1500
    assert code_block.spindle_speed == 12000


def test_code_blocks_number_conversions_with_decimal_values():

    code_block = CodeBlock.from_string("G1 X10.5 Y20.25 F1500.5 S12000.5 ; Move to position")
    assert code_block.feed_rate == 1500.5
    assert code_block.spindle_speed == 12000.5
