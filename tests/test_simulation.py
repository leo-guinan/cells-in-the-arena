import numpy as np

from cells_arena.config import Config
from cells_arena.entities import Task
from cells_arena.simulation import (
    CellSplitEvent,
    FusionResolvedEvent,
    FusionStartedEvent,
    Simulation,
    StateTransitionEvent,
)
from tests.helpers import make_cell


def test_simulation_records_state_transition():
    """High coordination cost should trigger a Strained transition."""

    cell = make_cell("volatile", [[0.0] * 5, [1.0] * 5])
    simulation = Simulation(
        cells=[cell],
        tasks=[],
        config=Config(T1=0.1, T2=0.9, delta_t=3),
    )

    simulation.step()

    assert simulation.time == 1
    assert any(isinstance(event, StateTransitionEvent) for event in simulation.events)


def test_simulation_proposes_and_resolves_fusion():
    """Tasks requiring combined capability should spawn fusion contexts."""

    cell_a = make_cell("cell-a", [[0.6] * 5])
    cell_b = make_cell("cell-b", [[0.6] * 5])
    task = Task(
        id="task-1",
        required_capabilities=np.ones(5, dtype=np.float64),
        difficulty=1.0,
        time_pressure=1.0,
        payoff=10.0,
    )

    simulation = Simulation(
        cells=[cell_a, cell_b],
        tasks=[task],
        config=Config(fusion_timeout=1),
    )

    simulation.step()
    assert any(isinstance(event, FusionStartedEvent) for event in simulation.events)

    simulation.step()
    assert any(isinstance(event, FusionResolvedEvent) for event in simulation.events)


def test_simulation_runs_many_steps_and_splits():
    """The harness survives long runs and emits fission events."""

    cell = make_cell("volatile", [[0.0] * 5, [1.0] * 5])
    simulation = Simulation(
        cells=[cell],
        tasks=[],
        config=Config(T1=0.1, T2=0.2, delta_t=1),
    )

    simulation.previous_variances[cell.id] = 0.0

    for _ in range(100):
        simulation.step()

    assert simulation.time == 100
    assert any(isinstance(event, CellSplitEvent) for event in simulation.events)

