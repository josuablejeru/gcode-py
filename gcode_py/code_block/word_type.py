from enum import Enum


class WordType(Enum):
    """G-code address letters.

    Members are named for the letter rather than one usage, because the meaning is
    context dependent: K is an arc offset after G2/G3 but a thread pitch after G33,
    and R is an arc radius on a mill but a retract plane in a canned cycle.
    """

    A = "A"  # Rotation about X
    B = "B"  # Rotation about Y
    C = "C"  # Rotation about Z
    D = "D"  # Tool radius compensation offset
    E = "E"  # Precision feed rate (threading)
    F = "F"  # Feed rate
    H = "H"  # Tool length offset index
    I = "I"  # noqa: E741 - arc centre offset along X
    J = "J"  # Arc centre offset along Y
    K = "K"  # Arc centre offset along Z / thread pitch
    L = "L"  # Loop count / fixture offset
    P = "P"  # Dwell time / cycle parameter
    Q = "Q"  # Peck depth / cycle parameter
    R = "R"  # Arc radius / retract plane
    S = "S"  # Spindle speed
    T = "T"  # Tool selection
    U = "U"  # Incremental X (lathe)
    V = "V"  # Incremental Y (lathe)
    W = "W"  # Incremental Z (lathe)
    X = "X"
    Y = "Y"
    Z = "Z"
    LINE_NUMBER = "N"
    PROGRAM_NUMBER = "O"
    PROGRAM_MARKER = "%"
    COMMENT = ";"
