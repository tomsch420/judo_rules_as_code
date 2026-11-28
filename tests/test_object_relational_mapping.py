"""
The object-relational mapping ORMatic generates from the package's dataclasses.
"""

from __future__ import annotations

from krrood.ormatic.data_access_objects.dao import DataAccessObject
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


def test_the_interface_maps_neither_exceptions_nor_the_values_of_enums():
    """
    An exception, or a dataclass only an enum's members are instances of, has no table,
    since a column of the class holding an enum stores it.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import Base
    from judo_rules_as_code.rulebook.edition import OlympicCycle, Publication
    from judo_rules_as_code.rulebook.exceptions import NoValueInForce
    from judo_rules_as_code.rulebook.rule import Provision

    mapped = {
        mapper.class_.original_class()
        for mapper in Base.registry.mappers
        if issubclass(mapper.class_, DataAccessObject)
    }

    assert mapped.isdisjoint({OlympicCycle, Publication, Provision, NoValueInForce})
