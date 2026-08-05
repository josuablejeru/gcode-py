from decimal import Decimal
from typing import NamedTuple


class Point(NamedTuple):
    """Represents a point in 3D space."""

    x: Decimal | None
    y: Decimal | None
    z: Decimal | None
