"""
Dated parameters stored in and read back from the database.
"""

from __future__ import annotations

from krrood.ormatic.data_access_objects.helper import to_dao

from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter

# %% round trip


def test_a_dated_parameter_reads_back_with_its_values_and_rules(
    in_memory_testing_session,
):
    """
    The contest duration of seniors read back holds the same dated values, each with the
    rule that set it.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import (
        DatedParameterDAO,
    )

    parameter = RefereeingParameter.SENIOR_CONTEST_DURATION.value
    in_memory_testing_session.add(to_dao(parameter))
    in_memory_testing_session.commit()

    restored = in_memory_testing_session.query(DatedParameterDAO).one().from_dao()

    assert restored == parameter
