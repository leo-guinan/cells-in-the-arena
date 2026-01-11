"""Unit and property tests for fission logic."""

from __future__ import annotations

from typing import Iterable
import uuid

import numpy as np
from hypothesis import assume, given, settings, strategies as st
from hypothesis.strategies import composite

from cells_arena.config import Config
from cells_arena.entities import Cell, Member, Task
from cells_arena.fission import is_fission_eligible, split
from cells_arena.fusion import FusionContext
from cells_arena.metrics import alignment_variance
from tests.helpers import make_cell
from cells_arena.state_machines import FusionState


def _build_member(identifier: str, vector: Iterable[float]) -> Member:
    array = np.array(vector, dtype=np.float64)
    return Member(
        id=identifier,
        preference_vector=array,
        coordination_tolerance=0.5,
        task_affinity=array,
    )


def test_is_fission_eligible_requires_two_members():
    cell = Cell(
        id="solo",
        members={_build_member("solo", [0.0, 0.0])},
        local_goal="test",
        trust_level=0.5,
    )
    assert not is_fission_eligible(cell, 0.0, Config())


@given(st.lists(st.floats(min_value=0.0, max_value=1.0), min_size=2, max_size=4))
def test_split_preserves_history_and_members(vector_values):
    members = {
        _build_member(str(uuid.uuid4()), values)
        for values in vector_values
    }
    cell = Cell(
        id="parent",
        members=members,
        local_goal="split",
        trust_level=0.5,
    )

    child_a, child_b = split(cell)

    assert child_a.history == [cell.id]
    assert child_b.history == [cell.id]
    assert child_a.members.union(child_b.members) == cell.members


@settings(max_examples=1200)
@given(
    st.lists(
        st.lists(st.floats(0.0, 1.0), min_size=3, max_size=3),
        min_size=2,
        max_size=5,
    )
)
def test_split_improves_variance_at_least_one_child(vectors):
    members = {
        _build_member(f"member-{idx}", vector)
        for idx, vector in enumerate(vectors)
    }
    cell = Cell(
        id="parent",
        members=members,
        local_goal="split",
        trust_level=0.5,
    )

    parent_variance = alignment_variance(cell.members, cell.norm_vector)

    assume(len(members) >= 2)

    child_a, child_b = split(cell)

    child_variances = [
        alignment_variance(child.members, child.norm_vector)
        for child in (child_a, child_b)
    ]

    assert any(variance <= parent_variance for variance in child_variances)


@composite
def _cell_vectors(draw):
    dims = draw(st.integers(min_value=2, max_value=4))
    count = draw(st.integers(min_value=2, max_value=3))
    return [
        [
            draw(
                st.lists(
                    st.floats(0.0, 1.0),
                    min_size=dims,
                    max_size=dims,
                )
            )
        ]
        for _ in range(count)
    ]


@settings(max_examples=1200)
@given(_cell_vectors())
def test_combined_capabilities_equal_sum(cell_vectors):
    cells = [
        make_cell(f"cell-{idx}", vectors)
        for idx, vectors in enumerate(cell_vectors)
    ]

    dims = cells[0].norm_vector.shape[0]
    placeholder_task = Task(
        id="placeholder",
        required_capabilities=np.zeros(dims, dtype=np.float64),
        difficulty=1.0,
        time_pressure=1.0,
        payoff=1.0,
    )
    context = FusionContext(
        id="fusion",
        cells=cells,
        task=placeholder_task,
        state=FusionState.FusionActive,
        timeout=1,
    )

    combined = context.combined_capabilities
    expected = np.sum(
        np.vstack([cell.norm_vector for cell in cells]),
        axis=0,
    )

    assert np.allclose(combined, expected)

