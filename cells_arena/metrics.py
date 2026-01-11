"""Metrics for measuring cell dynamics."""

from typing import Any

import numpy as np
import numpy.typing as npt

from cells_arena.entities import Member


def alignment_variance(
    members: set[Member],
    norm_vector: npt.NDArray[np.floating[Any]],
) -> float:
    """Compute alignment variance: mean euclidean distance from norm vector.

    Args:
        members: Set of members to measure.
        norm_vector: The reference vector (typically cell norm).

    Returns:
        Mean euclidean distance of member preference vectors from norm_vector.
        Returns 0.0 for empty or single-member sets.
    """
    if len(members) <= 1:
        return 0.0

    distances: list[float] = []
    for member in members:
        dist = float(np.linalg.norm(member.preference_vector - norm_vector))
        distances.append(dist)

    return float(np.mean(distances))


def coordination_cost(
    member_count: int,
    alignment_variance: float,
    interaction_density: float,
) -> float:
    """Compute coordination cost for a cell.

    Formula: member_count * alignment_variance * interaction_density

    Args:
        member_count: Number of members in the cell.
        alignment_variance: The alignment variance of the cell.
        interaction_density: The interaction density configuration value.

    Returns:
        Coordination cost as a float >= 0.
    """
    return float(member_count * alignment_variance * interaction_density)
