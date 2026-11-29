"""
Contest timelines stored in and read back from the database.
"""

from __future__ import annotations

import pytest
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


@pytest.mark.parametrize(
    "timeline_fixture", ["two_waza_ari_and_three_yuko", "choke_given_up"]
)
def test_a_timeline_reads_back_with_its_scores(
    in_memory_testing_session, request: pytest.FixtureRequest, timeline_fixture: str
):
    """
    Throw, hold and ippon-only scores read back as they were given, a hold score
    pointing at its Osaekomi.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import (
        ContestTimelineDAO,
    )

    timeline = request.getfixturevalue(timeline_fixture)
    in_memory_testing_session.add(to_dao(timeline))
    in_memory_testing_session.commit()

    restored = in_memory_testing_session.query(ContestTimelineDAO).one().from_dao()

    assert restored == timeline


@pytest.mark.parametrize(
    "timeline_fixture", ["three_shido", "kawazu_gake_after_a_shido"]
)
def test_a_timeline_reads_back_with_its_penalties(
    in_memory_testing_session, request: pytest.FixtureRequest, timeline_fixture: str
):
    """
    Shido, with or without their act, and direct hansoku-make read back as they were
    given.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import (
        ContestTimelineDAO,
    )

    timeline = request.getfixturevalue(timeline_fixture)
    in_memory_testing_session.add(to_dao(timeline))
    in_memory_testing_session.commit()

    restored = in_memory_testing_session.query(ContestTimelineDAO).one().from_dao()

    assert restored == timeline


@pytest.mark.parametrize(
    "timeline_fixture", ["absent_at_the_last_call", "injured_by_their_own_action"]
)
def test_a_timeline_reads_back_with_its_withdrawal_and_age_category(
    in_memory_testing_session, request: pytest.FixtureRequest, timeline_fixture: str
):
    """
    A withdrawal reads back with its reason, and the timeline with its age category.
    """
    from judo_rules_as_code.object_relational_mapping.ormatic_interface import (
        ContestTimelineDAO,
    )

    timeline = request.getfixturevalue(timeline_fixture)
    in_memory_testing_session.add(to_dao(timeline))
    in_memory_testing_session.commit()

    restored = in_memory_testing_session.query(ContestTimelineDAO).one().from_dao()

    assert restored == timeline
