"""State machine definitions for cell lifecycle."""

from __future__ import annotations

from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cells_arena.config import Config
    from cells_arena.entities import Cell


class CellState(Enum):
    """Cell lifecycle states."""

    Stable = auto()
    Strained = auto()
    FissionCandidate = auto()
    Split = auto()


class FusionState(Enum):
    """Fusion lifecycle states for temporary coordination between cells."""

    Separate = auto()
    FusionProposed = auto()
    FusionActive = auto()
    FusionResolved = auto()


def evaluate_cell_state(cell: Cell, config: Config) -> CellState:
    """Evaluate and update the cell's state based on coordination cost thresholds.

    State transitions:
    - Stable -> Strained when coordination_cost > T1
    - Strained -> Stable when coordination_cost <= T1
    - Strained -> FissionCandidate when coordination_cost > T2 for delta_t steps
    - FissionCandidate -> Split is triggered by separate function (fission.split)

    Args:
        cell: The cell to evaluate.
        config: Configuration with T1, T2, delta_t thresholds.

    Returns:
        The new cell state after evaluation.
    """
    cost = cell.coordination_cost
    current_state = cell.state
    new_state = current_state

    if current_state == CellState.Split:
        return current_state

    if cost > config.T2:
        if current_state == CellState.Strained:
            cell.strain_duration += 1
            if cell.strain_duration >= config.delta_t:
                new_state = CellState.FissionCandidate
                cell.history.append(
                    f"State: Strained -> FissionCandidate (strain_duration={cell.strain_duration})"
                )
        elif current_state == CellState.Stable:
            new_state = CellState.Strained
            cell.strain_duration = 1
            cell.history.append(f"State: Stable -> Strained (cost={cost:.3f} > T1={config.T1})")
        elif current_state == CellState.FissionCandidate:
            pass
    elif cost > config.T1:
        if current_state == CellState.Stable:
            new_state = CellState.Strained
            cell.strain_duration = 1
            cell.history.append(f"State: Stable -> Strained (cost={cost:.3f} > T1={config.T1})")
        elif current_state == CellState.Strained:
            cell.strain_duration += 1
        elif current_state == CellState.FissionCandidate:
            pass
    else:
        if current_state == CellState.Strained:
            new_state = CellState.Stable
            cell.strain_duration = 0
            cell.history.append(f"State: Strained -> Stable (cost={cost:.3f} <= T1={config.T1})")
        elif current_state == CellState.FissionCandidate:
            new_state = CellState.Stable
            cell.strain_duration = 0
            cell.history.append(f"State: FissionCandidate -> Stable (cost={cost:.3f} <= T1={config.T1})")

    cell.state = new_state
    return new_state


def trigger_split(cell: Cell) -> None:
    """Trigger the Split state transition for a FissionCandidate cell.

    This is called after fission has been executed.

    Args:
        cell: The cell to mark as Split.
    """
    if cell.state == CellState.FissionCandidate:
        cell.history.append("State: FissionCandidate -> Split")
        cell.state = CellState.Split
