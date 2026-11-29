"""
The contest time, which runs only while the referee has not stopped the contest.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import (
    ContestPhase,
    Hajime,
    Mate,
    SonoMama,
    Yoshi,
)
from judo_rules_as_code.contest.exceptions import AnnouncementOutOfOrder
from judo_rules_as_code.rulebook.age_category import AgeCategory
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% contest time


def test_contest_time_runs_only_from_hajime_or_yoshi_to_the_next_stop(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    After Sore-made the contest time is the sum of the periods the contest ran.
    """
    (
        hajime,
        mate,
        second_hajime,
        sono_mama,
        yoshi,
        second_mate,
        third_hajime,
        sore_made,
    ) = stopped_by_mate_and_sono_mama.events
    expected = (
        (mate.announced_at - hajime.announced_at)
        + (sono_mama.announced_at - second_hajime.announced_at)
        + (second_mate.announced_at - yoshi.announced_at)
        + (sore_made.announced_at - third_hajime.announced_at)
    )

    contest_time = stopped_by_mate_and_sono_mama.contest_time(
        moment=sore_made.announced_at + datetime.timedelta(minutes=1)
    )

    assert contest_time.duration == expected


def test_contest_time_grows_with_the_moment_while_the_contest_runs(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    Between a Hajime and the next stop the contest time counts up to the moment asked.
    """
    hajime, mate, second_hajime, *_ = stopped_by_mate_and_sono_mama.events
    moment = second_hajime.announced_at + datetime.timedelta(seconds=10)

    contest_time = stopped_by_mate_and_sono_mama.contest_time(moment=moment)

    assert contest_time.duration == (mate.announced_at - hajime.announced_at) + (
        moment - second_hajime.announced_at
    )


def test_contest_time_stands_still_during_sono_mama(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    From Sono-mama to Yoshi the contest time does not change.
    """
    sono_mama, yoshi = stopped_by_mate_and_sono_mama.events[3:5]

    assert (
        stopped_by_mate_and_sono_mama.contest_time(
            moment=sono_mama.announced_at
        ).duration
        == stopped_by_mate_and_sono_mama.contest_time(
            moment=yoshi.announced_at
        ).duration
    )


def test_contest_time_names_the_rules_that_start_and_stop_it(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    The time after Sore-made is decided by Mate and Hajime, Sono-mama, Yoshi and the end
    of the contest.
    """
    sore_made = stopped_by_mate_and_sono_mama.events[-1]

    contest_time = stopped_by_mate_and_sono_mama.contest_time(
        moment=sore_made.announced_at
    )

    assert set(contest_time.rules) == {
        RefereeingRule.APPLICATION_OF_MATE,
        RefereeingRule.SONO_MAMA_STOPS_THE_CONTEST,
        RefereeingRule.YOSHI_RECOMMENCES_THE_CONTEST,
        RefereeingRule.END_OF_THE_CONTEST,
    }


# %% phases


def test_the_contest_is_held_between_sono_mama_and_yoshi(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    The phase at a moment is decided by the last announcement before it.
    """
    sono_mama = stopped_by_mate_and_sono_mama.events[3]

    assert (
        stopped_by_mate_and_sono_mama.phase(moment=sono_mama.announced_at)
        is ContestPhase.HELD
    )


def test_the_contest_waits_before_the_first_hajime(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    Before the first Hajime the contest has not begun.
    """
    hajime = stopped_by_mate_and_sono_mama.events[0]

    assert (
        stopped_by_mate_and_sono_mama.phase(
            moment=hajime.announced_at - datetime.timedelta(seconds=1)
        )
        is ContestPhase.WAITING
    )


# %% announcements out of order


def test_yoshi_after_mate_is_out_of_order(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    Only Hajime recommences a contest stopped by Mate.
    """
    with pytest.raises(AnnouncementOutOfOrder):
        ContestTimeline(
            contest_date=contest_date,
            age_category=age_category,
            first_called=white_competitor,
            second_called=blue_competitor,
            events=[
                Hajime(announced_at=datetime.timedelta(seconds=0)),
                Mate(announced_at=datetime.timedelta(seconds=10)),
                Yoshi(announced_at=datetime.timedelta(seconds=20)),
            ],
        )


def test_sono_mama_while_waiting_is_out_of_order(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    Sono-mama stops a running contest only.
    """
    with pytest.raises(AnnouncementOutOfOrder):
        ContestTimeline(
            contest_date=contest_date,
            age_category=age_category,
            first_called=white_competitor,
            second_called=blue_competitor,
            events=[
                Hajime(announced_at=datetime.timedelta(seconds=0)),
                Mate(announced_at=datetime.timedelta(seconds=10)),
                SonoMama(announced_at=datetime.timedelta(seconds=20)),
            ],
        )


def test_mate_after_sono_mama_waits_for_hajime(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    Mate during Sono-mama returns the athletes to their positions, and Hajime, not
    Yoshi, recommences the contest.
    """
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            SonoMama(announced_at=datetime.timedelta(seconds=10)),
            Mate(announced_at=datetime.timedelta(seconds=20)),
            Hajime(announced_at=datetime.timedelta(seconds=30)),
        ],
    )

    assert timeline.phase(moment=datetime.timedelta(seconds=25)) is ContestPhase.WAITING
