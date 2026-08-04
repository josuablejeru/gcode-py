"""Words and code blocks are immutable value objects.

The Python data model forbids hashing mutable objects: "if the object's hash value
changes, it will be in the wrong hash bucket". CodeBlock hashes a tuple of Words, and
CPython caches tuple hashes, so a single mutable Word used to leave a block's hash
stale forever -- an equal block could no longer find it in a dict.

These tests hold that door shut. Edits go through replace helpers that return new
objects; Program is the one mutable layer.
"""

from decimal import Decimal

import pytest

from gcode_py.code_block import CodeBlock, Word, WordType
from gcode_py.program import Program


def test_word_value_cannot_be_assigned():
    word = Word(WordType.X, Decimal(5))

    with pytest.raises(AttributeError):
        word.value = Decimal(9)  # type: ignore[misc]


def test_word_type_cannot_be_assigned():
    word = Word(WordType.X, Decimal(5))

    with pytest.raises(AttributeError):
        word.word_type = WordType.Y  # type: ignore[misc]


def test_word_rejects_new_attributes():
    """__slots__ closes the back door of stashing state on a word."""
    word = Word(WordType.X, Decimal(5))

    with pytest.raises(AttributeError):
        word.feed_rate = Decimal(100)  # type: ignore[attr-defined]


def test_code_block_rejects_new_attributes():
    block = CodeBlock.from_string("G1 X10")

    with pytest.raises(AttributeError):
        block.words = ()  # type: ignore[attr-defined]


def test_block_stays_findable_in_a_dict():
    """The reproducer that used to fail: an equal block must find the entry."""
    block = CodeBlock.from_string("X5")
    lookup = {block: "found"}

    assert lookup[CodeBlock.from_string("X5")] == "found"
    assert lookup.get(CodeBlock.from_string("X9"), "missing") == "missing"


def test_editing_a_block_leaves_the_original_hash_intact():
    """Deriving a changed block must not disturb the one already used as a key."""
    block = CodeBlock.from_string("X5")
    lookup = {block: "found"}
    hash_before = hash(block)

    edited = block.replace_value(WordType.X, Decimal(9))

    assert hash(block) == hash_before
    assert lookup[CodeBlock.from_string("X5")] == "found"
    assert hash(edited) == hash(CodeBlock.from_string("X9"))
    assert str(block) == "X5"  # untouched


def test_words_shared_between_blocks_cannot_diverge():
    """Program.__add__ shares blocks; immutability makes that provably safe."""
    word = Word(WordType.X, Decimal(5))
    first, second = CodeBlock(word), CodeBlock(word)

    edited = first.replace_value(WordType.X, Decimal(9))

    assert str(first) == "X5"
    assert str(second) == "X5"
    assert str(edited) == "X9"


def test_program_blocks_are_independent_after_add():
    left = Program.from_string("a", "X5")
    right = Program.from_string("b", "X5")

    combined = left + right
    combined[0] = combined[0].replace_value(WordType.X, Decimal(9))

    assert combined.to_string() == "X9\nX5"
    assert left.to_string() == "X5"


def test_replace_word_returns_a_new_block():
    block = CodeBlock.from_string("G1 X10 F500")

    edited = block.replace_word(2, Word(WordType.F, Decimal(2000)))

    assert str(edited) == "G1 X10 F2000"
    assert str(block) == "G1 X10 F500"


def test_replace_value_targets_the_first_matching_word():
    block = CodeBlock.from_string("G1 X10 F500")

    assert str(block.replace_value(WordType.F, Decimal(2000))) == "G1 X10 F2000"


def test_replace_value_raises_when_the_word_is_absent():
    block = CodeBlock.from_string("G1 X10")

    with pytest.raises(ValueError, match="No F word in block: G1 X10"):
        block.replace_value(WordType.F, Decimal(2000))


def test_insert_word_returns_a_new_block():
    block = CodeBlock.from_string("G1 X10")

    edited = block.insert_word(2, Word(WordType.F, Decimal(500)))

    assert str(edited) == "G1 X10 F500"
    assert str(block) == "G1 X10"


def test_remove_word_returns_a_new_block():
    block = CodeBlock.from_string("G1 X10 F500")

    edited = block.remove_word(2)

    assert str(edited) == "G1 X10"
    assert str(block) == "G1 X10 F500"


@pytest.mark.parametrize(
    "edit",
    [
        lambda b: b.replace_word(1, Word(WordType.X, Decimal(99))),
        lambda b: b.replace_value(WordType.X, Decimal(99)),
        lambda b: b.insert_word(0, Word(WordType.F, Decimal(500))),
        lambda b: b.remove_word(1),
    ],
)
def test_edits_carry_the_line_number_over(edit):
    """The line number lives outside the words, so rebuilding must not drop it."""
    block = CodeBlock.from_string("N010 G1 X10")

    edited = edit(block)

    assert edited.original_line_number == 10
    assert edited.original_line_number_text == "010"


def test_edited_block_exports_with_its_line_number():
    program = Program.from_string("test", "N010 G1 X10 F500")

    program[0] = program[0].replace_value(WordType.F, Decimal(2000))

    assert program.to_string() == "N010 G1 X10 F2000"


def test_program_remains_mutable():
    program = Program.from_string("test", "G21\nG90")

    program.append(CodeBlock.from_string("G28"))
    program[0] = CodeBlock.from_string("G20")
    del program[1]

    assert program.to_string() == "G20\nG28"


def test_program_is_not_hashable():
    """A mutable sequence must not be hashable, for the same reason as before."""
    with pytest.raises(TypeError):
        hash(Program.from_string("test", "G21"))
