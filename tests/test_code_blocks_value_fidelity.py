"""Round-trip fidelity of word values.

Values are Decimal so they can be counted with, but a Decimal cannot represent
how a number was *written*: leading zeros carry no numeric information. Some
addresses are packed digit fields rather than quantities -- Fanuc's G76 P word is
three 2-digit fields (finishing passes / chamfer / thread angle) and a lathe's
T word is tool/offset -- so re-emitting them normalised changes what the machine
does. Each word therefore keeps the text it was parsed from alongside the Decimal.
"""

from decimal import Decimal

import pytest

from gcode_py.code_block import CodeBlock, Word, WordType

# --- Values that change meaning when normalised -----------------------------


def test_packed_g76_parameter_keeps_leading_zero():
    """G76 P020060 is 02 passes / 00 chamfer / 60 degrees, not the number 20060."""
    block = CodeBlock.from_string("G76 P020060 Q100 R0.05")

    assert str(block) == "G76 P020060 Q100 R0.05"


def test_lathe_tool_word_keeps_leading_zero():
    """T0101 is tool 01 with offset 01; T101 is a different four-digit field."""
    block = CodeBlock.from_string("G50 S2000 T0101")

    assert str(block) == "G50 S2000 T0101"


def test_dwell_parameter_keeps_leading_zero():
    block = CodeBlock.from_string("G04 P0500")

    assert str(block) == "G04 P0500"


# --- Values that are only written differently --------------------------------


@pytest.mark.parametrize(
    "source",
    [
        "G01 X05",  # leading zeros on command and axis words
        "X.5",  # no integer part
        "X+5",  # explicit plus sign
        "X1e2",  # exponent notation
        "X1.50",  # trailing zeros (already preserved by Decimal)
        "X-0.050",
    ],
)
def test_number_formatting_is_preserved(source: str):
    """The exporter must not rewrite how a number was spelled."""
    assert str(CodeBlock.from_string(source)) == source


# --- The Decimal is still a Decimal ------------------------------------------


def test_value_is_decimal_and_supports_arithmetic():
    """Users count with the Decimal; the original text is only for reading."""
    block = CodeBlock.from_string("G76 P020060 X10.5")
    p_word, x_word = block[1], block[2]

    assert p_word.value == Decimal(20060)
    assert x_word.value * 2 == Decimal("21.0")
    assert x_word.value + Decimal("0.1") == Decimal("10.6")


def test_decimal_arithmetic_stays_exact():
    """Decimal, not float: no binary rounding error."""
    block = CodeBlock.from_string("X0.1 Y0.2")

    assert block[0].value + block[1].value == Decimal("0.3")


def test_raw_value_is_readable_for_packed_words():
    """G76 P has to be readable digit by digit, which the Decimal cannot give you."""
    block = CodeBlock.from_string("G76 P020060")
    p_word = block[1]

    assert p_word.raw_value == "020060"
    assert p_word.raw_value[0:2] == "02"  # finishing passes
    assert p_word.raw_value[2:4] == "00"  # chamfer
    assert p_word.raw_value[4:6] == "60"  # thread angle


# --- Resilience: the original text must never outlive the value it described --


def test_replacing_a_value_drops_the_stale_original():
    """The new word has a different value, so the parsed spelling no longer applies."""
    word = CodeBlock.from_string("X05")[0]
    assert word.raw_value == "05"

    changed = word.replace(value=Decimal("7.5"))

    assert changed.raw_value is None
    assert str(CodeBlock(changed)) == "X7.5"
    assert word.raw_value == "05"  # the original is untouched


def test_replacing_only_the_word_type_keeps_the_original():
    """The value did not change, so its spelling still describes it."""
    word = CodeBlock.from_string("X05")[0]

    changed = word.replace(word_type=WordType.Y)

    assert changed.raw_value == "05"
    assert str(CodeBlock(changed)) == "Y05"


def test_replacing_with_text_captures_the_new_original():
    """Packed words can be rewritten by passing text."""
    word = CodeBlock.from_string("P900")[0]

    changed = word.replace(value="020060")

    assert changed.value == Decimal(20060)
    assert changed.raw_value == "020060"


def test_word_built_from_decimal_has_no_original():
    """Nothing was parsed, so there is no original spelling to preserve."""
    word = Word(WordType.X, Decimal("5.50"))

    assert word.raw_value is None
    assert str(CodeBlock(word)) == "X5.50"


def test_word_built_from_string_captures_the_original():
    """Constructing with text keeps that text, so packed words can be built by hand."""
    word = Word(WordType.P, "020060")

    assert word.value == Decimal(20060)
    assert word.raw_value == "020060"


def test_equality_and_hash_stay_numeric():
    """Spelling does not affect identity: X05 and X5 are the same position."""
    written_padded = Word(WordType.X, "05")
    written_plain = Word(WordType.X, "5")

    assert written_padded == written_plain
    assert hash(written_padded) == hash(written_plain)


def test_invalid_number_still_raises():
    with pytest.raises(ValueError, match="Invalid value for word type X"):
        Word.from_string("Xabc")
