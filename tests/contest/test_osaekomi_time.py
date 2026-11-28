"""
The osaekomi time, which runs from Osaekomi to the announcement that ends the hold.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.exceptions import (
    OsaekomiAcrossSonoMamaIsUnsettled,
    OsaekomiNotYetAnnounced,
)
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% end of the hold


def test_toketa_ends_the_osaekomi_time(hold_broken_by_toketa: ContestTimeline):
    """
    After Toketa the osaekomi time is the time from Osaekomi to Toketa, by Article 17.
    """
    _, osaekomi, toketa, mate = hold_broken_by_toketa.events

    osaekomi_time = hold_broken_by_toketa.osaekomi_time(
        osaekomi=osaekomi, moment=mate.announced_at
    )

    assert osaekomi_time.duration == toketa.announced_at - osaekomi.announced_at
    assert osaekomi_time.rules == [RefereeingRule.OSAEKOMI_TIME_CONTINUES]


def test_the_osaekomi_time_grows_with_the_moment_during_the_hold(
    hold_broken_by_toketa: ContestTimeline,
):
    """
    Before Toketa the osaekomi time counts up to the moment asked.
    """
    osaekomi = hold_broken_by_toketa.events[1]
    moment = osaekomi.announced_at + datetime.timedelta(seconds=6)

    osaekomi_time = hold_broken_by_toketa.osaekomi_time(
        osaekomi=osaekomi, moment=moment
    )

    assert osaekomi_time.duration == moment - osaekomi.announced_at


def test_the_announcement_of_ippon_ends_the_osaekomi_time(
    hold_ended_by_ippon: ContestTimeline,
):
    """
    The hold ends with the ippon it scores, before the Sore-made that follows.
    """
    _, osaekomi, ippon, sore_made = hold_ended_by_ippon.events

    osaekomi_time = hold_ended_by_ippon.osaekomi_time(
        osaekomi=osaekomi, moment=sore_made.announced_at
    )

    assert osaekomi_time.duration == ippon.announced_at - osaekomi.announced_at
    assert osaekomi_time.rules == [RefereeingRule.OSAEKOMI_TIME_CONTINUES]


# %% unsettled and impossible moments


def test_the_osaekomi_time_across_sono_mama_is_unsettled(
    hold_across_sono_mama: ContestTimeline,
):
    """
    No article says whether Sono-mama pauses the osaekomi time, so it is not derived.
    """
    _, osaekomi, sono_mama, _, toketa = hold_across_sono_mama.events

    with pytest.raises(OsaekomiAcrossSonoMamaIsUnsettled):
        hold_across_sono_mama.osaekomi_time(
            osaekomi=osaekomi, moment=toketa.announced_at
        )


def test_the_osaekomi_time_before_sono_mama_is_derived(
    hold_across_sono_mama: ContestTimeline,
):
    """
    Until the Sono-mama the hold runs as any other.
    """
    _, osaekomi, sono_mama, _, _ = hold_across_sono_mama.events
    moment = sono_mama.announced_at - datetime.timedelta(seconds=1)

    osaekomi_time = hold_across_sono_mama.osaekomi_time(
        osaekomi=osaekomi, moment=moment
    )

    assert osaekomi_time.duration == moment - osaekomi.announced_at


def test_no_osaekomi_time_before_the_osaekomi(hold_broken_by_toketa: ContestTimeline):
    """
    A hold has no time before it is announced.
    """
    osaekomi = hold_broken_by_toketa.events[1]

    with pytest.raises(OsaekomiNotYetAnnounced):
        hold_broken_by_toketa.osaekomi_time(
            osaekomi=osaekomi,
            moment=osaekomi.announced_at - datetime.timedelta(seconds=1),
        )
