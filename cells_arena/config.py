"""Configuration for the simulation."""

from dataclasses import dataclass


@dataclass
class Config:
    """Simulation configuration parameters."""

    T1: float = 0.4
    T2: float = 0.7
    delta_t: int = 5
    interaction_density: float = 1.0
    preference_dimensions: int = 5
    fusion_timeout: int = 5
