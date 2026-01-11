# PRD: M0 — Conceptual Spine

## Introduction

Establish a precise, non-ambiguous conceptual and mechanical foundation for the Cells in the Arena coordination system. M0 defines the *rules of the game* through a Python simulation/test harness implementing all primitives, state transitions, and measurable quantities.

**Core Insight:** Modern coordination systems fail because alignment diverges faster than systems can adapt. This system models coordination where:
- Units can split (fission) when misaligned
- Units can re-combine (fusion) only when new capability is required
- These dynamics are explicit, measurable, and observable

M0 succeeds when a solo developer can independently implement M1 without interpretive drift.

---

## Goals

- Define all core primitives (Member, Cell, Task) as Python dataclasses/classes
- Implement coordination cost and alignment variance metrics with canonical formulas
- Build state machines for Cell lifecycle (Stable → Strained → FissionCandidate → Split)
- Build state machines for Fusion lifecycle (Separate → Proposed → Active → Resolved)
- Formalize fission and fusion rules as testable predicates
- Provide threshold ranges with rationale for T1, T2, and Δt
- Achieve 100% test coverage via unit tests and property-based tests
- Produce a harness that can simulate cell dynamics without any UI or human input

---

## User Stories

### US-001: Define Member Entity
**Description:** As a developer, I need a Member class representing an agent with preferences so I can model coordination participants.

**Acceptance Criteria:**
- [ ] `Member` dataclass with `id: str`, `preference_vector: np.ndarray`, `coordination_tolerance: float`, `task_affinity: np.ndarray`
- [ ] Factory function to create members with random or specified preferences
- [ ] Preference vectors are n-dimensional (configurable, default n=5)
- [ ] Typecheck passes (mypy --strict)

### US-002: Define Cell Entity
**Description:** As a developer, I need a Cell class representing a coordination unit so I can model group dynamics.

**Acceptance Criteria:**
- [ ] `Cell` dataclass with `id: str`, `members: set[Member]`, `local_goal: str`, `norm_vector: np.ndarray`, `trust_level: float`, `history: list[str]`
- [ ] `norm_vector` computed as mean of member preference vectors
- [ ] `alignment_variance` property computed as mean distance from norm_vector
- [ ] `coordination_cost` property computed per canonical formula
- [ ] Lineage tracking via `history` (list of parent cell IDs)
- [ ] Typecheck passes

### US-003: Define Task Entity
**Description:** As a developer, I need a Task class representing work opportunities so I can model coordination challenges.

**Acceptance Criteria:**
- [ ] `Task` dataclass with `id: str`, `required_capabilities: np.ndarray`, `difficulty: float`, `time_pressure: float`, `payoff: float`
- [ ] Method to check if a cell (or set of cells) can satisfy requirements
- [ ] Typecheck passes

### US-004: Implement Coordination Cost Metric
**Description:** As a developer, I need the canonical coordination cost formula implemented so I can measure cell overhead.

**Acceptance Criteria:**
- [ ] `coordination_cost(cell) = |members| × alignment_variance × interaction_density`
- [ ] `interaction_density` defaults to 1.0 (configurable)
- [ ] Returns float ≥ 0
- [ ] Unit tests verify formula correctness
- [ ] Typecheck passes

### US-005: Implement Alignment Variance Metric
**Description:** As a developer, I need alignment variance computed so I can detect preference divergence.

**Acceptance Criteria:**
- [ ] `alignment_variance = mean(distance(p_i, norm_vector))` for all members
- [ ] Distance function is Euclidean (configurable)
- [ ] Returns 0.0 for single-member cells
- [ ] Unit tests verify edge cases
- [ ] Typecheck passes

### US-006: Implement Cell Lifecycle State Machine
**Description:** As a developer, I need the cell lifecycle state machine so I can model strain and fission dynamics.

**Acceptance Criteria:**
- [ ] States enum: `Stable`, `Strained`, `FissionCandidate`, `Split`
- [ ] Transition: Stable → Strained when `coordination_cost > T1`
- [ ] Transition: Strained → FissionCandidate when `coordination_cost > T2` for duration `Δt`
- [ ] Transition: FissionCandidate → Split on trigger
- [ ] State stored on Cell, transitions logged to history
- [ ] Unit tests for each transition
- [ ] Typecheck passes

### US-007: Implement Fission Rules
**Description:** As a developer, I need formalized fission rules so cells can split to restore coherence.

**Acceptance Criteria:**
- [ ] Fission eligibility: `coordination_cost > T2` AND `alignment_variance` increasing
- [ ] `split(cell) -> tuple[Cell, Cell]` partitions members to minimize post-split variance
- [ ] Child cells inherit lineage from parent
- [ ] Child cells have reset coordination cost (fresh state)
- [ ] Fission is lossless: all members preserved, history preserved
- [ ] Property-based tests verify invariants
- [ ] Typecheck passes

### US-008: Implement Fusion Lifecycle State Machine
**Description:** As a developer, I need the fusion lifecycle so cells can temporarily combine for tasks.

**Acceptance Criteria:**
- [ ] States enum: `Separate`, `FusionProposed`, `FusionActive`, `FusionResolved`
- [ ] `FusionContext` class representing temporary coordination layer (not a new Cell)
- [ ] Transition: Separate → FusionProposed when task requires combined capabilities
- [ ] Transition: FusionProposed → FusionActive on mutual acceptance
- [ ] Transition: FusionActive → FusionResolved on success, failure, or timeout
- [ ] Unit tests for each transition
- [ ] Typecheck passes

### US-009: Implement Fusion Rules
**Description:** As a developer, I need formalized fusion rules so cells can combine only when necessary.

**Acceptance Criteria:**
- [ ] Fusion allowed only if no single cell can satisfy task requirements
- [ ] Fusion allowed only if combined norm_vectors meet task thresholds
- [ ] Fusion is scope-limited (tied to specific task)
- [ ] Fusion is time-boxed (configurable timeout)
- [ ] Any cell can exit fusion at any time
- [ ] Fusion failure does not damage originating cells
- [ ] Property-based tests verify invariants
- [ ] Typecheck passes

### US-010: Define Threshold Ranges with Rationale
**Description:** As a developer, I need sensible threshold ranges so I can tune system behavior.

**Acceptance Criteria:**
- [ ] `T1` (strain threshold): range 0.3–0.5, rationale documented
- [ ] `T2` (fission threshold): range 0.6–0.8, rationale documented
- [ ] `Δt` (strain duration): range 3–10 time steps, rationale documented
- [ ] Thresholds exposed as configuration dataclass
- [ ] README documents how to tune thresholds
- [ ] Typecheck passes

### US-011: Build Simulation Harness
**Description:** As a developer, I need a simulation harness to run cell dynamics over time.

**Acceptance Criteria:**
- [ ] `Simulation` class with `step()` method advancing one time unit
- [ ] Simulation tracks all cells, tasks, and fusion contexts
- [ ] Each step: compute metrics, evaluate transitions, execute fissions/fusions
- [ ] Simulation emits events (cell created, cell split, fusion started, etc.)
- [ ] No UI, no human input—purely programmatic
- [ ] Integration tests run multi-step simulations
- [ ] Typecheck passes

### US-012: AI Advisory Stub
**Description:** As a developer, I need an AI advisory interface (stub) so M1 can plug in real AI.

**Acceptance Criteria:**
- [ ] `Advisor` protocol/interface with methods: `compute_metrics()`, `detect_thresholds()`, `propose_fission()`, `propose_fusion()`
- [ ] Default implementation returns computed values only (non-generative)
- [ ] Advisor cannot enforce decisions, override members, or optimize globally
- [ ] Typecheck passes

---

## Functional Requirements

- **FR-1:** Define `Member` with `preference_vector` (n-dimensional), `coordination_tolerance` (float), `task_affinity` (vector)
- **FR-2:** Define `Cell` with computed `norm_vector`, `alignment_variance`, `coordination_cost`, and `history`
- **FR-3:** Define `Task` with `required_capabilities`, `difficulty`, `time_pressure`, `payoff`
- **FR-4:** Implement `coordination_cost = |members| × alignment_variance × interaction_density`
- **FR-5:** Implement `alignment_variance = mean(distance(p_i, norm_vector))`
- **FR-6:** Implement Cell lifecycle state machine with states: Stable, Strained, FissionCandidate, Split
- **FR-7:** Implement fission: partition members to minimize post-split alignment variance
- **FR-8:** Implement Fusion lifecycle with states: Separate, FusionProposed, FusionActive, FusionResolved
- **FR-9:** Fusion creates temporary `FusionContext`, not a new Cell
- **FR-10:** Simulation harness executes time steps and emits events
- **FR-11:** Advisor interface is non-directive (compute and propose only)
- **FR-12:** All thresholds configurable via `Config` dataclass

---

## Non-Goals

- No user interfaces (CLI, web, or GUI)
- No real-time human input during simulation
- No machine learning or trained models
- No persistent identity across simulation runs
- No value alignment enforcement (only operational alignment)
- No network communication or distributed execution
- No performance optimization (correctness first)

---

## Technical Considerations

- **Language:** Python 3.11+
- **Type checking:** mypy with `--strict`
- **Testing:** pytest for unit tests, hypothesis for property-based tests
- **Dependencies:** numpy for vector operations, dataclasses for entities
- **Structure:**
  ```
  cells_arena/
    __init__.py
    entities.py      # Member, Cell, Task
    metrics.py       # coordination_cost, alignment_variance
    state_machines.py # CellState, FusionState, transitions
    fission.py       # split logic
    fusion.py        # fusion logic
    simulation.py    # Simulation harness
    advisor.py       # Advisor protocol and default impl
    config.py        # Thresholds and configuration
  tests/
    test_entities.py
    test_metrics.py
    test_state_machines.py
    test_fission.py
    test_fusion.py
    test_simulation.py
    conftest.py      # hypothesis profiles, fixtures
  ```

---

## Threshold Ranges & Rationale

| Threshold | Range | Rationale |
|-----------|-------|-----------|
| T1 (strain) | 0.3–0.5 | Below 0.3: too sensitive, constant strain. Above 0.5: cells remain stable despite significant misalignment. |
| T2 (fission) | 0.6–0.8 | Must be meaningfully higher than T1. Below 0.6: fission too easy. Above 0.8: cells persist in dysfunction. |
| Δt (duration) | 3–10 steps | Below 3: transient spikes cause splits. Above 10: prolonged dysfunction before recovery. |

---

## Success Metrics

- All primitives have unambiguous type definitions
- Fission and fusion rules are mechanically testable (100% branch coverage)
- A developer can implement M1 by reading only this PRD and the code
- Property-based tests find no invariant violations after 10,000 examples
- Disagreements are about threshold values, not semantic meaning

---

## Open Questions

- Should alignment variance use Euclidean distance, cosine similarity, or be configurable?
- How should n-dimensional preference space dimensionality be chosen?
- Should fission partitioning use k-means, spectral clustering, or greedy heuristic?
- What event format should the simulation emit (dataclass, dict, protocol)?

---

## One-Sentence Contract

> **M0 defines a coordination system where splitting restores coherence and fusion creates new capability—without central control.**

---

## Glossary

| Term | Definition |
|------|------------|
| Cell | A bounded coordination unit containing members |
| Fission | Voluntary or triggered splitting of a cell into ≥2 children |
| Fusion | Temporary creation of a shared coordination layer between cells |
| Alignment | Operational preference compatibility (not moral agreement) |
| Coordination Cost | Overhead of collective decision-making within a cell |
| Norm Vector | Aggregate preference vector for a cell (mean of members) |
| Alignment Variance | Measure of internal preference divergence |
