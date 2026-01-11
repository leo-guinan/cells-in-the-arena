"""Fission logic for cell splitting."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cells_arena.config import Config
    from cells_arena.entities import Cell


def is_fission_eligible(
    cell: Cell, previous_variance: float, config: Config
) -> bool:
    """Check if a cell is eligible for fission.

    A cell is eligible for fission when:
    - It has at least 2 members (fission requires splitting)
    - Its coordination_cost exceeds T2 threshold
    - Its alignment_variance exceeds the previous variance (divergence detected)

    Args:
        cell: The cell to check for fission eligibility.
        previous_variance: The alignment variance from the previous time step.
        config: Simulation configuration containing T2 threshold.

    Returns:
        True if the cell is eligible for fission.
    """
    if len(cell.members) < 2:
        return False

    if cell.coordination_cost <= config.T2:
        return False

    if cell.alignment_variance <= previous_variance:
        return False

    return True
