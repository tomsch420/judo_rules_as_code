"""
Contest timelines built for the behaviour each test checks, announced on a real-time
clock that starts at the first Hajime.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import (
    Athlete,
    Competitor,
    Gender,
    Grade,
    GradeKind,
    JudogiColour,
)
from judo_rules_as_code.contest.event import (
    Cancellation,
    Hajime,
    Mate,
    Osaekomi,
    Score,
    Shido,
    SonoMama,
    SoreMade,
    TechnicalScore,
    Toketa,
    Yoshi,
)
from judo_rules_as_code.contest.timeline import ContestTimeline

# %% contest date


@pytest.fixture
def contest_date() -> datetime.date:
    """
    A day the refereeing rules of the version of 21 January 2026 apply on.
    """
    return datetime.date(2026, 2, 7)


# %% competitors


@pytest.fixture
def white_competitor() -> Competitor:
    """
    A fictional athlete in the white judogi.
    """
    return Competitor(
        athlete=Athlete(
            family_name="Lindqvist",
            given_name="Mara",
            date_of_birth=datetime.date(2001, 5, 14),
            gender=Gender.FEMALE,
            country_code="SWE",
            club="Judoklubben Norr",
            grade=Grade(kind=GradeKind.DAN, level=2),
        ),
        judogi_colour=JudogiColour.WHITE,
        weigh_in_weight=56.8,
    )


@pytest.fixture
def blue_competitor() -> Competitor:
    """
    A fictional athlete in the blue judogi.
    """
    return Competitor(
        athlete=Athlete(
            family_name="Okafor",
            given_name="Adaeze",
            date_of_birth=datetime.date(2003, 11, 2),
            gender=Gender.FEMALE,
            country_code="NGR",
            grade=Grade(kind=GradeKind.DAN, level=1),
        ),
        judogi_colour=JudogiColour.BLUE,
        weigh_in_weight=56.1,
    )


# %% contest time


@pytest.fixture
def stopped_by_mate_and_sono_mama(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest stopped once by Mate and once by Sono-mama, then finished by Sore-made.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=30)),
            Hajime(announced_at=datetime.timedelta(seconds=50)),
            SonoMama(announced_at=datetime.timedelta(seconds=70)),
            Yoshi(announced_at=datetime.timedelta(seconds=80)),
            Mate(announced_at=datetime.timedelta(seconds=100)),
            Hajime(announced_at=datetime.timedelta(seconds=120)),
            SoreMade(announced_at=datetime.timedelta(seconds=135)),
        ],
    )


# %% osaekomi time


@pytest.fixture
def hold_broken_by_toketa(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in white holds the athlete in blue until Toketa.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=40),
                holding_athlete=white_competitor.athlete,
            ),
            Toketa(announced_at=datetime.timedelta(seconds=52)),
            Mate(announced_at=datetime.timedelta(seconds=60)),
        ],
    )


@pytest.fixture
def hold_ended_by_ippon(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which a hold of the athlete in blue scores ippon, then Sore-made.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=90),
                holding_athlete=blue_competitor.athlete,
            ),
            Score(
                announced_at=datetime.timedelta(seconds=110),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.IPPON,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=111)),
        ],
    )


@pytest.fixture
def hold_across_sono_mama(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the referee announces Sono-mama during a hold, then Yoshi.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=40),
                holding_athlete=white_competitor.athlete,
            ),
            SonoMama(announced_at=datetime.timedelta(seconds=45)),
            Yoshi(announced_at=datetime.timedelta(seconds=60)),
            Toketa(announced_at=datetime.timedelta(seconds=62)),
        ],
    )


# %% corrections


@pytest.fixture
def waza_ari_replaced_by_yuko(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which a waza-ari of the athlete in white is cancelled after review and
    given as yuko, and the athlete in blue receives one shido.
    """
    waza_ari = Score(
        announced_at=datetime.timedelta(seconds=20),
        athlete=white_competitor.athlete,
        technical_score=TechnicalScore.WAZA_ARI,
    )
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            waza_ari,
            Mate(announced_at=datetime.timedelta(seconds=21)),
            Shido(
                announced_at=datetime.timedelta(seconds=22),
                athlete=blue_competitor.athlete,
            ),
            Cancellation(
                announced_at=datetime.timedelta(seconds=50), cancelled=waza_ari
            ),
            Score(
                announced_at=datetime.timedelta(seconds=51),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.YUKO,
            ),
            Hajime(announced_at=datetime.timedelta(seconds=60)),
        ],
    )
