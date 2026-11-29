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
    GivingUpScore,
    Hajime,
    HansokuMake,
    HoldScore,
    Mate,
    Osaekomi,
    Shido,
    SonoMama,
    SoreMade,
    TechnicalScore,
    ThrowScore,
    Toketa,
    Yoshi,
)
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.prohibited_act import ProhibitedAct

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
    osaekomi = Osaekomi(
        announced_at=datetime.timedelta(seconds=90),
        holding_athlete=blue_competitor.athlete,
    )
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            osaekomi,
            HoldScore(
                announced_at=datetime.timedelta(seconds=110),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.IPPON,
                osaekomi=osaekomi,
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
    waza_ari = ThrowScore(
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
            ThrowScore(
                announced_at=datetime.timedelta(seconds=51),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.YUKO,
            ),
            Hajime(announced_at=datetime.timedelta(seconds=60)),
        ],
    )


# %% scores


@pytest.fixture
def two_waza_ari_and_three_yuko(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in white throws for waza-ari and holds for waza-ari
    until Toketa, and the athlete in blue throws for yuko three times.
    """
    osaekomi = Osaekomi(
        announced_at=datetime.timedelta(seconds=100),
        holding_athlete=white_competitor.athlete,
    )
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=20),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.YUKO,
            ),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=40),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.WAZA_ARI,
            ),
            Mate(announced_at=datetime.timedelta(seconds=41)),
            Hajime(announced_at=datetime.timedelta(seconds=50)),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=60),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.YUKO,
            ),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=80),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.YUKO,
            ),
            osaekomi,
            Toketa(announced_at=datetime.timedelta(seconds=113)),
            HoldScore(
                announced_at=datetime.timedelta(seconds=114),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.WAZA_ARI,
                osaekomi=osaekomi,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=115)),
        ],
    )


@pytest.fixture
def hold_scored_above_its_osaekomi_time(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which a hold of seven seconds is given waza-ari.
    """
    osaekomi = Osaekomi(
        announced_at=datetime.timedelta(seconds=40),
        holding_athlete=white_competitor.athlete,
    )
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            osaekomi,
            Toketa(announced_at=datetime.timedelta(seconds=47)),
            HoldScore(
                announced_at=datetime.timedelta(seconds=48),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.WAZA_ARI,
                osaekomi=osaekomi,
            ),
        ],
    )


@pytest.fixture
def hold_scored_twice(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which one hold of twelve seconds is given waza-ari twice.
    """
    osaekomi = Osaekomi(
        announced_at=datetime.timedelta(seconds=40),
        holding_athlete=white_competitor.athlete,
    )
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            osaekomi,
            Toketa(announced_at=datetime.timedelta(seconds=52)),
            HoldScore(
                announced_at=datetime.timedelta(seconds=53),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.WAZA_ARI,
                osaekomi=osaekomi,
            ),
            HoldScore(
                announced_at=datetime.timedelta(seconds=54),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.WAZA_ARI,
                osaekomi=osaekomi,
            ),
        ],
    )


@pytest.fixture
def choke_given_up(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in blue gives up to a choke of the athlete in white.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            GivingUpScore(
                announced_at=datetime.timedelta(seconds=75),
                athlete=white_competitor.athlete,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=76)),
        ],
    )


# %% penalties


@pytest.fixture
def three_shido(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in blue is given a shido for a false attack, one for
    a negative position and a third, for leg grabbing, after each Mate.
    """
    blue = blue_competitor.athlete
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=40)),
            Shido(
                announced_at=datetime.timedelta(seconds=41),
                athlete=blue,
                prohibited_act=ProhibitedAct.FALSE_ATTACK,
            ),
            Hajime(announced_at=datetime.timedelta(seconds=45)),
            Mate(announced_at=datetime.timedelta(seconds=90)),
            Shido(
                announced_at=datetime.timedelta(seconds=91),
                athlete=blue,
                prohibited_act=ProhibitedAct.NEGATIVE_POSITION,
            ),
            Hajime(announced_at=datetime.timedelta(seconds=95)),
            Mate(announced_at=datetime.timedelta(seconds=130)),
            Shido(
                announced_at=datetime.timedelta(seconds=131),
                athlete=blue,
                prohibited_act=ProhibitedAct.LEG_GRABBING,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=132)),
        ],
    )


@pytest.fixture
def kawazu_gake_after_a_shido(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in blue is given a shido without a recorded reason,
    then direct hansoku-make for kawazu-gake.
    """
    blue = blue_competitor.athlete
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=30)),
            Shido(announced_at=datetime.timedelta(seconds=31), athlete=blue),
            Hajime(announced_at=datetime.timedelta(seconds=35)),
            Mate(announced_at=datetime.timedelta(seconds=70)),
            HansokuMake(
                announced_at=datetime.timedelta(seconds=90),
                athlete=blue,
                prohibited_act=ProhibitedAct.KAWAZU_GAKE,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=91)),
        ],
    )


@pytest.fixture
def derogatory_gesture_after_the_third_shido(
    three_shido: ContestTimeline, blue_competitor: Competitor
) -> ContestTimeline:
    """
    The contest of :func:`three_shido`, after whose Sore-made the athlete in blue makes
    a derogatory gesture and is given direct hansoku-make.
    """
    return ContestTimeline(
        contest_date=three_shido.contest_date,
        first_called=three_shido.first_called,
        second_called=three_shido.second_called,
        events=[
            *three_shido.events,
            HansokuMake(
                announced_at=datetime.timedelta(seconds=140),
                athlete=blue_competitor.athlete,
                prohibited_act=ProhibitedAct.DEROGATORY_CALLS_OR_GESTURES,
            ),
        ],
    )


@pytest.fixture
def head_dive(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in white dives head first into an uchi-mata and is
    given direct hansoku-make.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=55)),
            HansokuMake(
                announced_at=datetime.timedelta(seconds=75),
                athlete=white_competitor.athlete,
                prohibited_act=ProhibitedAct.HEAD_DIVING,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=76)),
        ],
    )


@pytest.fixture
def hand_forced_onto_the_face(
    contest_date: datetime.date,
    white_competitor: Competitor,
    blue_competitor: Competitor,
) -> ContestTimeline:
    """
    A contest in which the athlete in blue forces a hand onto the face of the athlete in
    white in an obvious anti-sporting manner and is given direct hansoku-make for it.
    """
    return ContestTimeline(
        contest_date=contest_date,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=20)),
            HansokuMake(
                announced_at=datetime.timedelta(seconds=40),
                athlete=blue_competitor.athlete,
                prohibited_act=ProhibitedAct.HAND_OR_FOOT_ON_THE_FACE,
            ),
            SoreMade(announced_at=datetime.timedelta(seconds=41)),
        ],
    )
