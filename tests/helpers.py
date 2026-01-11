"""Test helpers for consistently creating deterministic entities."""

import numpy as np

from cells_arena.entities import Cell, Member


def make_member(member_id: str, vector: list[float]) -> Member:
    """Produce a deterministic member based on a preference vector."""

    return Member(
        id=member_id,
        preference_vector=np.array(vector, dtype=np.float64),
        coordination_tolerance=0.5,
        task_affinity=np.array(vector, dtype=np.float64),
    )


def make_cell(cell_id: str, vectors: list[list[float]]) -> Cell:
    """Construct a cell from the supplied member preference vectors."""

    members = {
        make_member(f"{cell_id}-{idx}", vector)
        for idx, vector in enumerate(vectors)
    }
    return Cell(
        id=cell_id,
        members=members,
        local_goal="coordinate",
        trust_level=0.5,
    )

