"""
The colours that tell a contest's two athletes apart, by judogi or by belt.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.event import (
    AthleteColour,
    AthleteMarking,
    Hajime,
    Shido,
)
from judo_rules_as_code.contest.exceptions import AthleteColourNotInMarking
from judo_rules_as_code.contest.timeline import ContestTimeline

# %% marking by belt


def test_a_contest_marked_by_belts_names_the_athlete_in_red(
    contest_date: datetime.date,
):
    """
    In a contest whose athletes wear a white and a red belt, a shido is given to the
    athlete in red.
    """
    shido = Shido(
        announced_at=datetime.timedelta(seconds=10), athlete=AthleteColour.RED
    )

    timeline = ContestTimeline(
        contest_date=contest_date,
        marking=AthleteMarking.BELT,
        events=[Hajime(announced_at=datetime.timedelta(seconds=0)), shido],
    )

    assert timeline.standing_opinions(moment=shido.announced_at) == [shido]


def test_a_colour_the_marking_does_not_use_is_refused(contest_date: datetime.date):
    """
    No athlete wears blue in a contest marked by a white and a red belt.
    """
    with pytest.raises(AthleteColourNotInMarking):
        ContestTimeline(
            contest_date=contest_date,
            marking=AthleteMarking.BELT,
            events=[
                Hajime(announced_at=datetime.timedelta(seconds=0)),
                Shido(
                    announced_at=datetime.timedelta(seconds=10),
                    athlete=AthleteColour.BLUE,
                ),
            ],
        )


# %% marking by judogi


def test_a_contest_is_marked_by_judogi_unless_told_otherwise(
    stopped_by_mate_and_sono_mama: ContestTimeline,
):
    """
    The refereeing rules tell the athletes apart by a white and a blue judogi.
    """
    assert stopped_by_mate_and_sono_mama.marking is AthleteMarking.JUDOGI
    assert AthleteMarking.JUDOGI.colours == frozenset(
        {AthleteColour.WHITE, AthleteColour.BLUE}
    )
