"""State machine definitions for cell lifecycle."""

from enum import Enum, auto


class CellState(Enum):
    """Cell lifecycle states."""

    Stable = auto()
    Strained = auto()
    FissionCandidate = auto()
    Split = auto()
