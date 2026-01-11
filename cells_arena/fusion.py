"""Fusion logic for temporary cell coordination."""

from __future__ import annotations

import uuid

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from cells_arena.entities import Cell, Task
    from cells_arena.state_machines import FusionState


@dataclass
class FusionContext:
    """Temporary coordination layer for cells working together on a task.

    FusionContext is NOT a Cell - it represents a temporary coordination layer
    that allows multiple cells to combine their capabilities without merging.
    Cells maintain their individual identities and can exit the fusion context.
    """

    id: str
    cells: list[Cell]
    task: Task
    state: FusionState
    timeout: int
    elapsed: int = field(default=0)

    @property
    def combined_capabilities(self) -> npt.NDArray[np.floating[Any]]:
        """Compute combined capabilities as sum of cell norm_vectors.

        Returns:
            Sum of all cell norm_vectors in this fusion context.
        """
        if not self.cells:
            return np.zeros(1, dtype=np.float64)

        vectors = [cell.norm_vector for cell in self.cells]
        stacked: npt.NDArray[np.floating[Any]] = np.vstack(vectors)
        result: npt.NDArray[np.floating[Any]] = np.sum(stacked, axis=0)
        return result


def can_fuse(cells: list[Cell], task: Task) -> bool:
    """Determine if the provided cells can fuse to satisfy the task requirements.

    A fusion is valid only if every participating cell individually fails to
    satisfy the task and the combined capabilities meet the task thresholds.
    """
    if len(cells) < 2:
        return False

    if any(task.can_satisfy(cell.norm_vector) for cell in cells):
        return False

    vectors = [cell.norm_vector for cell in cells]
    stacked: npt.NDArray[np.floating[Any]] = np.vstack(vectors)
    combined = np.sum(stacked, axis=0)
    return task.can_satisfy(combined)


def propose_fusion(cells: list[Cell], task: Task, timeout: int) -> "FusionContext":
    """Create a FusionContext representing a proposed fusion."""
    from cells_arena.state_machines import FusionState

    context = FusionContext(
        id=str(uuid.uuid4()),
        cells=list(cells),
        task=task,
        state=FusionState.FusionProposed,
        timeout=timeout,
    )
    return context


def accept_fusion(context: "FusionContext") -> "FusionContext":
    """Activate an existing proposed FusionContext."""
    from cells_arena.state_machines import FusionState

    context.state = FusionState.FusionActive
    context.elapsed = 0
    return context


def resolve_fusion(context: "FusionContext", success: bool) -> "FusionContext":
    """Resolve a fusion once it completes or fails.

    Cells are unaffected when the fusion resolves; only the context state changes.
    """
    from cells_arena.state_machines import FusionState

    context.state = FusionState.FusionResolved
    context.elapsed = context.timeout if success else 0
    return context


def exit_fusion(context: "FusionContext", cell: Cell) -> "FusionContext":
    """Remove a cell from an active fusion context without damaging the cell."""
    remaining = [existing for existing in context.cells if existing.id != cell.id]
    context.cells = remaining
    return context
