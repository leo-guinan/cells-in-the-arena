"""Tests covering the cell lifecycle transitions."""

from cells_arena.config import Config
from cells_arena.state_machines import CellState, evaluate_cell_state
from tests.helpers import make_cell


def test_stable_to_strained_transition():
    cell = make_cell("strain", [[0.0] * 3, [1.0] * 3])
    config = Config(T1=0.1, T2=10.0, delta_t=3)

    new_state = evaluate_cell_state(cell, config)

    assert new_state == CellState.Strained
    assert cell.state == CellState.Strained


def test_strained_to_fission_candidate_after_duration():
    cell = make_cell("fission", [[0.0] * 3, [1.0] * 3])
    config = Config(T1=0.1, T2=0.1, delta_t=2)

    evaluate_cell_state(cell, config)
    result = evaluate_cell_state(cell, config)

    assert result == CellState.FissionCandidate
    assert cell.strain_duration >= config.delta_t


def test_strained_reverts_to_stable_when_cost_drops():
    cell = make_cell("recover", [[0.0] * 3, [1.0] * 3])
    config = Config(T1=0.1, T2=0.2, delta_t=2)

    evaluate_cell_state(cell, config)

    config.T1 = 10.0
    config.T2 = 10.0
    new_state = evaluate_cell_state(cell, config)

    assert new_state == CellState.Stable
    assert cell.strain_duration == 0

