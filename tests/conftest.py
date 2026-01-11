"""Pytest configuration and fixtures."""

import pytest

from cells_arena.config import Config


@pytest.fixture
def config() -> Config:
    """Provide default configuration for tests."""
    return Config()
