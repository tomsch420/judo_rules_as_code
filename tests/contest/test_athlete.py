"""
Athletes, and the competitors they are in one contest.
"""

from __future__ import annotations

import dataclasses
import datetime

import pytest

from judo_rules_as_code.contest.athlete import (
    Athlete,
    BeltColour,
    Competitor,
    JudogiColour,
)
from judo_rules_as_code.contest.event import Hajime, Shido
from judo_rules_as_code.contest.exceptions import (
    AthleteNotInContest,
    CompetitorsLookAlike,
)
from judo_rules_as_code.rulebook.age_category import AgeCategory
from judo_rules_as_code.contest.timeline import ContestTimeline

# %% age


def test_the_age_counts_completed_years(white_competitor: Competitor):
    """
    The day before the birthday the athlete is a year younger than on it.
    """
    athlete = white_competitor.athlete
    birthday = athlete.date_of_birth.replace(year=athlete.date_of_birth.year + 20)

    assert athlete.age(day=birthday) == 20
    assert athlete.age(day=birthday - datetime.timedelta(days=1)) == 19


# %% telling the competitors apart


def test_competitors_in_white_judogi_are_told_apart_by_their_belts(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    In a tournament without blue judogi, a white and a red belt tell the athletes apart,
    and a shido names the athlete, not a colour.
    """
    with_white_belt = dataclasses.replace(
        white_competitor, belt_colour=BeltColour.WHITE
    )
    with_red_belt = dataclasses.replace(
        blue_competitor,
        judogi_colour=JudogiColour.WHITE,
        belt_colour=BeltColour.RED,
    )
    shido = Shido(
        announced_at=datetime.timedelta(seconds=10), athlete=with_red_belt.athlete
    )

    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=with_white_belt,
        second_called=with_red_belt,
        events=[Hajime(announced_at=datetime.timedelta(seconds=0)), shido],
    )

    assert timeline.standing_opinions(moment=shido.announced_at) == [shido]


def test_competitors_in_the_same_colours_are_refused(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    Two white judogi without belts of different colours leave the referee no way to tell
    the athletes apart.
    """
    with pytest.raises(CompetitorsLookAlike):
        ContestTimeline(
            contest_date=contest_date,
            age_category=age_category,
            first_called=white_competitor,
            second_called=dataclasses.replace(
                blue_competitor, judogi_colour=JudogiColour.WHITE
            ),
            events=[],
        )


def test_an_athlete_outside_the_contest_is_refused(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    A shido cannot be given to an athlete who does not compete in the contest.
    """
    stranger = dataclasses.replace(blue_competitor.athlete, given_name="Somebody")

    with pytest.raises(AthleteNotInContest):
        ContestTimeline(
            contest_date=contest_date,
            age_category=age_category,
            first_called=white_competitor,
            second_called=blue_competitor,
            events=[
                Hajime(announced_at=datetime.timedelta(seconds=0)),
                Shido(announced_at=datetime.timedelta(seconds=10), athlete=stranger),
            ],
        )
