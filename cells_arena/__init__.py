"""Cells in the Arena - Simulation harness for coordination primitives."""

from cells_arena.config import Config
from cells_arena.entities import Cell, Member, Task, create_member
from cells_arena.fission import is_fission_eligible, split
from cells_arena.metrics import alignment_variance, coordination_cost
from cells_arena.state_machines import CellState, FusionState, evaluate_cell_state, trigger_split

__all__ = [
    "Cell",
    "CellState",
    "Config",
    "FusionState",
    "Member",
    "Task",
    "alignment_variance",
    "coordination_cost",
    "create_member",
    "evaluate_cell_state",
    "is_fission_eligible",
    "split",
    "trigger_split",
]
