"""Simulation harness and event definitions for the system."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from cells_arena.config import Config
from cells_arena.entities import Cell, Task
from cells_arena.fission import is_fission_eligible, split
from cells_arena.fusion import (
    FusionContext,
    accept_fusion,
    can_fuse,
    propose_fusion,
    resolve_fusion,
)
from cells_arena.state_machines import CellState, FusionState, evaluate_cell_state


@dataclass
class Event:
    """Base event emitted by the simulation."""

    timestamp: int
    event_type: str


@dataclass
class CellCreatedEvent(Event):
    """Emitted when a cell is created or derived from a split."""

    cell_id: str
    parent_ids: list[str] | None = None


@dataclass
class CellSplitEvent(Event):
    """Emitted when a cell splits into children."""

    parent_id: str
    child_ids: list[str]


@dataclass
class FusionStartedEvent(Event):
    """Emitted when fusion is accepted and moves to active."""

    fusion_id: str
    task_id: str
    cell_ids: list[str]


@dataclass
class FusionResolvedEvent(Event):
    """Emitted when a fusion context resolves (success, timeout, or failure)."""

    fusion_id: str
    task_id: str
    success: bool
    reason: str


@dataclass
class StateTransitionEvent(Event):
    """Emitted when a cell changes states."""

    cell_id: str
    previous_state: CellState
    new_state: CellState


@dataclass
class Simulation:
    """Harness that steps cells, fissions, and fusions through time."""

    cells: list[Cell] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=list)
    fusion_contexts: list[FusionContext] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    time: int = 0
    config: Config = field(default_factory=Config)
    previous_variances: dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.previous_variances = {
            cell.id: cell.alignment_variance for cell in self.cells
        }
        for cell in self.cells:
            parent_ids = list(cell.history) if cell.history else None
            self.events.append(
                CellCreatedEvent(
                    timestamp=self.time,
                    event_type="cell_created",
                    cell_id=cell.id,
                    parent_ids=parent_ids,
                )
            )

    def step(self) -> None:
        """Advance the simulation by one time unit."""

        self.time += 1
        self._evaluate_cell_states()
        self._process_fissions()
        self._manage_fusion_contexts()
        self._propose_new_fusions()
        self.previous_variances = {
            cell.id: cell.alignment_variance for cell in self.cells
        }

    def _evaluate_cell_states(self) -> None:
        for cell in self.cells:
            previous_state = cell.state
            new_state = evaluate_cell_state(cell, self.config)
            if previous_state != new_state:
                self.events.append(
                    StateTransitionEvent(
                        timestamp=self.time,
                        event_type="state_transition",
                        cell_id=cell.id,
                        previous_state=previous_state,
                        new_state=new_state,
                    )
                )

    def _process_fissions(self) -> None:
        next_cells: list[Cell] = []
        for cell in self.cells:
            previous_variance = self.previous_variances.get(
                cell.id, cell.alignment_variance
            )
            if is_fission_eligible(cell, previous_variance, self.config):
                child_a, child_b = split(cell)
                self.events.append(
                    CellSplitEvent(
                        timestamp=self.time,
                        event_type="cell_split",
                        parent_id=cell.id,
                        child_ids=[child_a.id, child_b.id],
                    )
                )
                for child in (child_a, child_b):
                    self.events.append(
                        CellCreatedEvent(
                            timestamp=self.time,
                            event_type="cell_created",
                            cell_id=child.id,
                            parent_ids=[cell.id],
                        )
                    )
                next_cells.extend([child_a, child_b])
                continue
            next_cells.append(cell)
        self.cells = next_cells

    def _manage_fusion_contexts(self) -> None:
        active_contexts: list[FusionContext] = []
        for context in self.fusion_contexts:
            if context.state == FusionState.FusionActive:
                context.elapsed += 1
                success = context.task.can_satisfy(context.combined_capabilities)
                if context.elapsed >= context.timeout:
                    resolve_fusion(context, success)
                    self.events.append(
                        FusionResolvedEvent(
                            timestamp=self.time,
                            event_type="fusion_resolved",
                            fusion_id=context.id,
                            task_id=context.task.id,
                            success=success,
                            reason="timeout" if success else "failure",
                        )
                    )
                    continue
            active_contexts.append(context)
        self.fusion_contexts = active_contexts

    def _propose_new_fusions(self) -> None:
        for task in self.tasks:
            if self._has_active_fusion(task):
                continue
            if any(task.can_satisfy(cell.norm_vector) for cell in self.cells):
                continue
            for pair in combinations(self.cells, 2):
                if can_fuse(list(pair), task):
                    context = propose_fusion(
                        list(pair),
                        task,
                        timeout=self.config.fusion_timeout,
                    )
                    accept_fusion(context)
                    self.fusion_contexts.append(context)
                    self.events.append(
                        FusionStartedEvent(
                            timestamp=self.time,
                            event_type="fusion_started",
                            fusion_id=context.id,
                            task_id=task.id,
                            cell_ids=[cell.id for cell in pair],
                        )
                    )
                    break

    def _has_active_fusion(self, task: Task) -> bool:
        return any(
            context.task.id == task.id
            and context.state != FusionState.FusionResolved
            for context in self.fusion_contexts
        )

