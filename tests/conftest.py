"""
The test session's set-up, generating the object-relational mapping first, and the
database fixture.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

# %% generated interface


def pytest_configure(config):
    """
    Generate the object-relational mapping classes before the tests import them, in an
    interpreter of their own so the tests hold no stale classes.

    Under xdist only the process spawning the workers generates, so they never write the
    one file at once.
    """
    if hasattr(config, "workerinput"):
        return
    repository_root = Path(__file__).resolve().parents[1]
    generation_script_path = (
        repository_root / "scripts" / "generate_object_relational_mapping.py"
    )
    subprocess.run([sys.executable, str(generation_script_path)], check=True)


# %% database


@pytest.fixture(scope="function")
def in_memory_testing_session():
    """
    A session on an empty in-memory SQLite database holding the package's tables.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import Base
    from krrood.ormatic.utils import create_engine
    from sqlalchemy.orm import sessionmaker

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    return sessionmaker(bind=engine)()
