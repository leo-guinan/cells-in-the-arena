"""Tests ensuring entity dataclasses behave as expected."""

import numpy as np

from cells_arena.entities import Cell, Member, Task, create_member
from cells_arena.metrics import alignment_variance, coordination_cost


def test_create_member_defaults(config):
    member = create_member(config)
    assert member.preference_vector.shape == (config.preference_dimensions,)
    assert 0.0 <= member.coordination_tolerance <= 1.0


def test_cell_computed_properties():
    member_a = Member(
        id="a",
        preference_vector=np.array([0.0, 0.0], dtype=np.float64),
        coordination_tolerance=0.5,
        task_affinity=np.array([0.0, 0.0], dtype=np.float64),
    )
    member_b = Member(
        id="b",
        preference_vector=np.array([1.0, 1.0], dtype=np.float64),
        coordination_tolerance=0.5,
        task_affinity=np.array([1.0, 1.0], dtype=np.float64),
    )

    cell = Cell(
        id="cell",
        members={member_a, member_b},
        local_goal="align",
        trust_level=0.5,
    )

    expected_norm = np.array([0.5, 0.5], dtype=np.float64)
    assert np.allclose(cell.norm_vector, expected_norm)
    assert np.isclose(
        cell.alignment_variance, alignment_variance(cell.members, cell.norm_vector)
    )
    assert np.isclose(
        cell.coordination_cost,
        coordination_cost(len(cell.members), cell.alignment_variance, 1.0),
    )


def test_task_can_satisfy():
    task = Task(
        id="task",
        required_capabilities=np.array([0.5, 0.5], dtype=np.float64),
        difficulty=1.0,
        time_pressure=1.0,
        payoff=1.0,
    )

    capabilities = np.array([0.6, 0.8], dtype=np.float64)
    assert task.can_satisfy(capabilities)
    assert not task.can_satisfy(np.array([0.4, 0.8], dtype=np.float64))

