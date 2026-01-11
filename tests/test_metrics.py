"""Unit tests for alignment variance and coordination cost."""

import numpy as np

from cells_arena.metrics import alignment_variance, coordination_cost
from cells_arena.entities import Member


def _make_member(member_id: str, vector: list[float]) -> Member:
    return Member(
        id=member_id,
        preference_vector=np.array(vector, dtype=np.float64),
        coordination_tolerance=0.5,
        task_affinity=np.array(vector, dtype=np.float64),
    )


def test_alignment_variance_single_member_zero():
    member = _make_member("solo", [0.0, 0.0, 0.0])
    assert alignment_variance({member}, member.preference_vector) == 0.0


def test_alignment_variance_known_value():
    members = {
        _make_member("a", [0.0, 0.0]),
        _make_member("b", [1.0, 0.0]),
        _make_member("c", [0.0, 1.0]),
    }
    norm = np.array([1 / 3, 1 / 3], dtype=np.float64)
    variance = alignment_variance(members, norm)

    expected = np.mean(
        [
            np.linalg.norm(member.preference_vector - norm)
            for member in members
        ]
    )
    assert np.isclose(variance, expected)


def test_coordination_cost_formula():
    cost = coordination_cost(3, 0.2, 1.0)
    assert np.isclose(cost, 0.6)

