"""Tests for the non-directive Advisor protocol."""

import numpy as np

from cells_arena.advisor import DefaultAdvisor
from cells_arena.config import Config
from cells_arena.entities import Task
from tests.helpers import make_cell


def test_default_advisor_computes_metrics_consistently():
    """The advisor reports the same metrics available on the cell."""

    cell = make_cell("advisor", [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
    advisor = DefaultAdvisor()

    metrics = advisor.compute_metrics(cell)

    assert np.isclose(metrics["alignment_variance"], cell.alignment_variance)
    assert np.isclose(metrics["coordination_cost"], cell.coordination_cost)


def test_default_advisor_threshold_detection():
    """Threshold detection mirrors the configured T1/T2 comparison."""

    cell = make_cell("threshold", [[0.0] * 3, [1.0] * 3])
    advisor = DefaultAdvisor()
    config = Config(T1=0.01, T2=0.1)

    thresholds = advisor.detect_thresholds(cell, config)

    assert thresholds["over_T1"]
    assert thresholds["over_T2"]


def test_default_advisor_proposes_actions():
    """Fission/fusion proposals reuse the underlying rules."""

    cell = make_cell("fission", [[0.0] * 3, [1.0] * 3])
    task = Task(
        id="task",
        required_capabilities=np.ones(3, dtype=np.float64),
        difficulty=1.0,
        time_pressure=1.0,
        payoff=1.0,
    )
    advisor = DefaultAdvisor()
    config = Config(T1=0.01, T2=0.1, delta_t=1)

    assert advisor.propose_fission(cell, cell.alignment_variance - 0.01, config)
    assert advisor.propose_fusion([cell, cell], task)

