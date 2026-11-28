"""
The object-relational mapping ORMatic generates from the package's dataclasses.
"""

from __future__ import annotations

from sqlalchemy import inspect

# %% generated interface


def test_the_interface_creates_its_tables(in_memory_testing_session):
    """
    The interface ``tests/conftest.py`` generated imports, and its tables are created on
    an empty database.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import Base

    tables = set(inspect(in_memory_testing_session.get_bind()).get_table_names())

    assert tables == set(Base.metadata.tables)
