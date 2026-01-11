"""Cells in the Arena - Simulation harness for coordination primitives."""

from cells_arena.config import Config
from cells_arena.entities import Cell, Member, Task, create_member
from cells_arena.fission import is_fission_eligible, split
from cells_arena.fusion import (
    FusionContext,
    accept_fusion,
    can_fuse,
    exit_fusion,
    propose_fusion,
    resolve_fusion,
)
from cells_arena.advisor import Advisor, DefaultAdvisor
from cells_arena.metrics import alignment_variance, coordination_cost
from cells_arena.simulation import (
    CellCreatedEvent,
    CellSplitEvent,
    Event,
    FusionResolvedEvent,
    FusionStartedEvent,
    Simulation,
    StateTransitionEvent,
)
from cells_arena.state_machines import CellState, FusionState, evaluate_cell_state, trigger_split

__all__ = [
    "Cell",
    "CellState",
    "Config",
    "FusionContext",
    "FusionState",
    "Member",
    "Task",
    "alignment_variance",
    "coordination_cost",
    "create_member",
    "evaluate_cell_state",
    "Event",
    "CellCreatedEvent",
    "CellSplitEvent",
    "FusionStartedEvent",
    "FusionResolvedEvent",
    "StateTransitionEvent",
    "Simulation",
    "Advisor",
    "DefaultAdvisor",
    "is_fission_eligible",
    "split",
    "can_fuse",
    "propose_fusion",
    "accept_fusion",
    "resolve_fusion",
    "exit_fusion",
    "trigger_split",
]
