"""Tests for fusion rules and properties."""

import numpy as np
from hypothesis import given, settings, strategies as st
from hypothesis.strategies import composite
from hypothesis.strategies import composite

from cells_arena.entities import Task
from cells_arena.fusion import (
    accept_fusion,
    can_fuse,
    exit_fusion,
    FusionContext,
    propose_fusion,
    resolve_fusion,
)
from cells_arena.state_machines import FusionState
from tests.helpers import make_cell


def _build_task(vector):
    return Task(
        id="task",
        required_capabilities=np.array(vector, dtype=np.float64),
        difficulty=1.0,
        time_pressure=1.0,
        payoff=1.0,
    )


def test_can_fuse_requires_combined_capability():
    cell = make_cell("solo", [[0.0, 0.0]])
    task = _build_task([0.5, 0.5])

    assert not can_fuse([cell], task)


def test_can_fuse_with_combined_cells():
    cell_a = make_cell("a", [[0.3, 0.3]])
    cell_b = make_cell("b", [[0.3, 0.3]])
    task = _build_task([0.6, 0.6])

    assert can_fuse([cell_a, cell_b], task)


@settings(max_examples=1200)
@given(st.booleans())
def test_resolve_fusion_leaves_cells_unchanged(success: bool):
    cells = [make_cell("a", [[0.0, 1.0]]), make_cell("b", [[1.0, 0.0]])]
    task = _build_task([1.0, 1.0])
    context = propose_fusion(cells, task, timeout=1)
    accept_fusion(context)

    before = list(context.cells)
    resolve_fusion(context, success=success)

    assert context.state == FusionState.FusionResolved
    assert context.cells == before


def test_exit_fusion_removes_cell_but_preserves_others():
    cells = [make_cell("a", [[0.0, 1.0]]), make_cell("b", [[1.0, 0.0]])]
    task = _build_task([1.0, 1.0])
    context = propose_fusion(cells, task, timeout=1)
    accept_fusion(context)

    exit_fusion(context, cells[0])

    assert len(context.cells) == 1
    assert context.cells[0].id == cells[1].id


@composite
def _fusion_cell_vectors(draw):
    dims = draw(st.integers(min_value=2, max_value=4))
    count = draw(st.integers(min_value=2, max_value=4))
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
@given(_fusion_cell_vectors())
def test_combined_capabilities_equal_sum(cell_vectors):
    cells = [
        make_cell(f"cell-{idx}", vectors)
        for idx, vectors in enumerate(cell_vectors)
    ]
    dims = cells[0].norm_vector.shape[0]
    task = _build_task([0.0] * dims)
    context = FusionContext(
        id="fusion",
        cells=cells,
        task=task,
        state=FusionState.FusionActive,
        timeout=1,
    )

    combined = context.combined_capabilities
    expected = np.sum(
        np.vstack([cell.norm_vector for cell in cells]),
        axis=0,
    )

    assert np.allclose(combined, expected)

