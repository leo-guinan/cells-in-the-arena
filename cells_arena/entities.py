"""Entity definitions for the simulation."""

from dataclasses import dataclass
from typing import Any
import uuid

import numpy as np
import numpy.typing as npt

from cells_arena.config import Config


@dataclass
class Member:
    """An agent with preferences participating in cells."""

    id: str
    preference_vector: npt.NDArray[np.floating[Any]]
    coordination_tolerance: float
    task_affinity: npt.NDArray[np.floating[Any]]


def create_member(
    config: Config,
    member_id: str | None = None,
    preference_vector: npt.NDArray[np.floating[Any]] | None = None,
    coordination_tolerance: float | None = None,
    task_affinity: npt.NDArray[np.floating[Any]] | None = None,
) -> Member:
    """Factory function to create a Member with random or specified preferences.

    Args:
        config: Simulation configuration for preference dimensions.
        member_id: Optional ID; generated if not provided.
        preference_vector: Optional preference vector; random if not provided.
        coordination_tolerance: Optional tolerance; random [0,1] if not provided.
        task_affinity: Optional task affinity; random if not provided.

    Returns:
        A new Member instance.
    """
    dims = config.preference_dimensions

    if member_id is None:
        member_id = str(uuid.uuid4())

    if preference_vector is None:
        preference_vector = np.random.random(dims).astype(np.float64)

    if coordination_tolerance is None:
        coordination_tolerance = float(np.random.random())

    if task_affinity is None:
        task_affinity = np.random.random(dims).astype(np.float64)

    return Member(
        id=member_id,
        preference_vector=preference_vector,
        coordination_tolerance=coordination_tolerance,
        task_affinity=task_affinity,
    )
