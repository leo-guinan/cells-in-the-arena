"""Advisor protocol for supervising coordination mechanics."""

from __future__ import annotations

from typing import Protocol

import numpy as np

from cells_arena.config import Config
from cells_arena.entities import Cell, Task
from cells_arena.fission import is_fission_eligible
from cells_arena.fusion import can_fuse
from cells_arena.metrics import alignment_variance, coordination_cost


class Advisor(Protocol):
    """Non-directive advisory interface stub for future AI modules."""

    def compute_metrics(self, cell: Cell) -> dict[str, float]:
        """Quantify alignment and coordination cost for the provided cell."""

    def detect_thresholds(self, cell: Cell, config: Config) -> dict[str, bool]:
        """Assess whether the cell violates the configured thresholds."""

    def propose_fission(
        self, cell: Cell, previous_variance: float, config: Config
    ) -> bool:
        """Recommend whether the cell should split (without enforcing it)."""

    def propose_fusion(self, cells: list[Cell], task: Task) -> bool:
        """Recommend whether the supplied cells should fuse for the task."""


class DefaultAdvisor:
    """Default advisor that reports computed values without overriding cells."""

    def compute_metrics(self, cell: Cell) -> dict[str, float]:
        """Return the basic metrics the simulation already computes."""
        return {
            "alignment_variance": float(cell.alignment_variance),
            "coordination_cost": float(cell.coordination_cost),
        }

    def detect_thresholds(self, cell: Cell, config: Config) -> dict[str, bool]:
        """Report which thresholds have been breached."""
        cost = cell.coordination_cost
        return {
            "over_T1": cost > config.T1,
            "over_T2": cost > config.T2,
        }

    def propose_fission(
        self, cell: Cell, previous_variance: float, config: Config
    ) -> bool:
        """Propose fission when the mechanics already mark the cell as eligible."""
        return is_fission_eligible(cell, previous_variance, config)

    def propose_fusion(self, cells: list[Cell], task: Task) -> bool:
        """Recommend fusion when the combined capabilities match the task."""
        return can_fuse(cells, task)

