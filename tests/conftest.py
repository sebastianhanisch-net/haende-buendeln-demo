"""Gemeinsame Fixtures: der Wurzelordner im Importpfad und die vorgerechneten Tabellen."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import hbd_evaluation as ev  # noqa: E402


@pytest.fixture(scope="session")
def tables():
    return ev.load_tables()
