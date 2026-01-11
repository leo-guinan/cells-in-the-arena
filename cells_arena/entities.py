"""Entity definitions for the simulation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any
import uuid

import numpy as np
import numpy.typing as npt

from cells_arena.config import Config

if TYPE_CHECKING:
    from cells_arena.state_machines import CellState


@dataclass
class Member:
    """An agent with preferences participating in cells."""

    id: str
    preference_vector: npt.NDArray[np.floating[Any]]
    coordination_tolerance: float
    task_affinity: npt.NDArray[np.floating[Any]]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Member):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass
class Task:
    """A work opportunity in the simulation."""

    id: str
    required_capabilities: npt.NDArray[np.floating[Any]]
    difficulty: float
    time_pressure: float
    payoff: float

    def can_satisfy(self, capabilities: npt.NDArray[np.floating[Any]]) -> bool:
        """Check if the given capabilities can satisfy this task's requirements.

        Args:
            capabilities: A numpy array of capability values.

        Returns:
            True if all capability dimensions meet or exceed requirements.
        """
        return bool(np.all(capabilities >= self.required_capabilities))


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


@dataclass
class Cell:
    """A cell containing members with computed metrics.

    Lineage is tracked via history (list of parent cell IDs).
    """

    id: str
    members: set[Member]
    local_goal: str
    trust_level: float
    history: list[str] = field(default_factory=list)
    _state: CellState | None = field(default=None, repr=False)
    strain_duration: int = 0

    @property
    def state(self) -> CellState:
        """Get the cell's current state. Defaults to Stable."""
        if self._state is None:
            from cells_arena.state_machines import CellState as CS

            return CS.Stable
        return self._state

    @state.setter
    def state(self, value: CellState) -> None:
        """Set the cell's state."""
        self._state = value

    @property
    def norm_vector(self) -> npt.NDArray[np.floating[Any]]:
        """Compute the norm vector as mean of member preference vectors.

        Returns:
            Mean preference vector of all members. Returns zeros if no members.
        """
        if not self.members:
            return np.zeros(1, dtype=np.float64)

        vectors = [m.preference_vector for m in self.members]
        stacked: npt.NDArray[np.floating[Any]] = np.vstack(vectors)
        result: npt.NDArray[np.floating[Any]] = np.mean(stacked, axis=0)
        return result

    @property
    def alignment_variance(self) -> float:
        """Compute alignment variance for this cell.

        Returns:
            Mean euclidean distance of member preferences from norm_vector.
        """
        from cells_arena.metrics import alignment_variance as compute_variance

        return compute_variance(self.members, self.norm_vector)

    @property
    def coordination_cost(self) -> float:
        """Compute coordination cost for this cell.

        Uses formula: member_count * alignment_variance * interaction_density.
        Note: Uses default interaction_density of 1.0.
        """
        from cells_arena.metrics import coordination_cost as compute_cost

        return compute_cost(len(self.members), self.alignment_variance, 1.0)
