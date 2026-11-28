"""
Contest timelines stored in and read back from the database.
"""

from __future__ import annotations

from krrood.ormatic.data_access_objects.helper import to_dao

from judo_rules_as_code.contest.timeline import ContestTimeline

# %% round trip


def test_a_timeline_reads_back_with_its_events_and_cancellations(
    in_memory_testing_session, waza_ari_replaced_by_yuko: ContestTimeline
):
    """
    The timeline read back holds the same events in the same order, the cancellation
    pointing at the waza-ari it withdraws.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import (
        ContestTimelineDAO,
    )

    in_memory_testing_session.add(to_dao(waza_ari_replaced_by_yuko))
    in_memory_testing_session.commit()

    restored = in_memory_testing_session.query(ContestTimelineDAO).one().from_dao()

    assert restored == waza_ari_replaced_by_yuko
    assert restored.events[4].cancelled is restored.events[1]
