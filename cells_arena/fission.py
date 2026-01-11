"""Fission logic for cell splitting."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from cells_arena.config import Config
    from cells_arena.entities import Cell, Member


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


def split(cell: Cell) -> tuple[Cell, Cell]:
    """Split a cell into two child cells.

    Partitions members to minimize post-split alignment variance using a greedy
    approach: sort members by their projection onto the first principal component
    of their preference vectors, then split in half.

    Args:
        cell: The cell to split. Must have at least 2 members.

    Returns:
        A tuple of two child cells, each containing a subset of the parent's members.

    Raises:
        ValueError: If the cell has fewer than 2 members.
    """
    from cells_arena.entities import Cell as CellClass

    if len(cell.members) < 2:
        raise ValueError("Cannot split a cell with fewer than 2 members")

    members_list = list(cell.members)

    sorted_members = _sort_by_first_principal_component(members_list)

    mid = len(sorted_members) // 2
    group_a = set(sorted_members[:mid])
    group_b = set(sorted_members[mid:])

    child_a = CellClass(
        id=str(uuid.uuid4()),
        members=group_a,
        local_goal=cell.local_goal,
        trust_level=cell.trust_level,
        history=[cell.id],
        _state=None,
        strain_duration=0,
    )

    child_b = CellClass(
        id=str(uuid.uuid4()),
        members=group_b,
        local_goal=cell.local_goal,
        trust_level=cell.trust_level,
        history=[cell.id],
        _state=None,
        strain_duration=0,
    )

    return (child_a, child_b)


def _sort_by_first_principal_component(
    members: list[Member],
) -> list[Member]:
    """Sort members by projection onto first principal component.

    Uses PCA on member preference vectors to find the direction of maximum
    variance, then sorts members by their projection onto this direction.

    Args:
        members: List of members to sort.

    Returns:
        Members sorted by first principal component projection.
    """
    if len(members) <= 1:
        return members

    vectors: npt.NDArray[np.floating[Any]] = np.vstack(
        [m.preference_vector for m in members]
    )

    centered = vectors - np.mean(vectors, axis=0)

    _, _, vh = np.linalg.svd(centered, full_matrices=False)
    first_pc: npt.NDArray[np.floating[Any]] = vh[0]

    projections: npt.NDArray[np.floating[Any]] = centered @ first_pc

    sorted_indices = np.argsort(projections)

    return [members[int(i)] for i in sorted_indices]
