"""
Contest timelines built for the behaviour each test checks, announced on a real-time
clock that starts at the first Hajime.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.event import (
    Cancellation,
    Hajime,
    AthleteColour,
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


# %% contest time


@pytest.fixture
def stopped_by_mate_and_sono_mama(contest_date: datetime.date) -> ContestTimeline:
    """
    A contest stopped once by Mate and once by Sono-mama, then finished by Sore-made.
    """
    return ContestTimeline(
        contest_date=contest_date,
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
def hold_broken_by_toketa(contest_date: datetime.date) -> ContestTimeline:
    """
    A contest in which the athlete in white holds the athlete in blue until Toketa.
    """
    return ContestTimeline(
        contest_date=contest_date,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=40),
                holding_athlete=AthleteColour.WHITE,
            ),
            Toketa(announced_at=datetime.timedelta(seconds=52)),
            Mate(announced_at=datetime.timedelta(seconds=60)),
        ],
    )


@pytest.fixture
def hold_ended_by_ippon(contest_date: datetime.date) -> ContestTimeline:
    """
    A contest in which a hold of the athlete in blue scores ippon, then Sore-made.
    """
    return ContestTimeline(
        contest_date=contest_date,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=90),
                holding_athlete=AthleteColour.BLUE,
            ),
            Score(
                announced_at=datetime.timedelta(seconds=110),
                athlete=AthleteColour.BLUE,
                technical_score=TechnicalScore.IPPON,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=111)),
        ],
    )


@pytest.fixture
def hold_across_sono_mama(contest_date: datetime.date) -> ContestTimeline:
    """
    A contest in which the referee announces Sono-mama during a hold, then Yoshi.
    """
    return ContestTimeline(
        contest_date=contest_date,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Osaekomi(
                announced_at=datetime.timedelta(seconds=40),
                holding_athlete=AthleteColour.WHITE,
            ),
            SonoMama(announced_at=datetime.timedelta(seconds=45)),
            Yoshi(announced_at=datetime.timedelta(seconds=60)),
            Toketa(announced_at=datetime.timedelta(seconds=62)),
        ],
    )


# %% corrections


@pytest.fixture
def waza_ari_replaced_by_yuko(contest_date: datetime.date) -> ContestTimeline:
    """
    A contest in which a waza-ari of the athlete in white is cancelled after review and
    given as yuko, and the athlete in blue receives one shido.
    """
    waza_ari = Score(
        announced_at=datetime.timedelta(seconds=20),
        athlete=AthleteColour.WHITE,
        technical_score=TechnicalScore.WAZA_ARI,
    )
    return ContestTimeline(
        contest_date=contest_date,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            waza_ari,
            Mate(announced_at=datetime.timedelta(seconds=21)),
            Shido(
                announced_at=datetime.timedelta(seconds=22), athlete=AthleteColour.BLUE
            ),
            Cancellation(
                announced_at=datetime.timedelta(seconds=50), cancelled=waza_ari
            ),
            Score(
                announced_at=datetime.timedelta(seconds=51),
                athlete=AthleteColour.WHITE,
                technical_score=TechnicalScore.YUKO,
            ),
            Hajime(announced_at=datetime.timedelta(seconds=60)),
        ],
    )
