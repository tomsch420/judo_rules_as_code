"""
The provisions that award a technical score: a throw's by its evaluation in tachi-waza,
a hold's by its osaekomi time, and a choke's or armlock's by the athlete giving up.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import (
    HoldScore,
    LossOfConsciousnessScore,
    Osaekomi,
    TechnicalScore,
    ThrowScore,
)
from judo_rules_as_code.contest.exceptions import (
    HoldScoreDisagreesWithOsaekomiTime,
    HoldScoreForTheHeldAthlete,
)
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% throws


@pytest.mark.parametrize(
    "technical_score, evaluation",
    [
        (TechnicalScore.IPPON, RefereeingRule.IPPON_FOR_A_THROW),
        (TechnicalScore.WAZA_ARI, RefereeingRule.WAZA_ARI_FOR_A_THROW),
        (TechnicalScore.YUKO, RefereeingRule.YUKO_FOR_A_THROW),
    ],
)
def test_a_throw_score_is_awarded_by_its_evaluation_in_tachi_waza(
    choke_given_up: ContestTimeline,
    white_competitor: Competitor,
    technical_score: TechnicalScore,
    evaluation: RefereeingRule,
):
    """
    Each score for a throw is awarded by the paragraph that evaluates it in tachi-waza.
    """
    throw = ThrowScore(
        announced_at=datetime.timedelta(seconds=10),
        athlete=white_competitor.athlete,
        technical_score=technical_score,
    )

    assert throw.awarding_rules(timeline=choke_given_up) == [evaluation]


# %% holds


def test_a_hold_of_twenty_seconds_is_awarded_ippon_by_its_osaekomi_time(
    hold_ended_by_ippon: ContestTimeline,
):
    """
    The ippon of a hold is awarded by the ippon evaluation in ne-waza, the osaekomi time
    in force on the contest date, and the rule that ended the hold.
    """
    ippon = hold_ended_by_ippon.events[2]
    in_force = RefereeingParameter.OSAEKOMI_TIME_FOR_IPPON.value.value_on(
        day=hold_ended_by_ippon.contest_date
    )

    assert ippon.awarding_rules(timeline=hold_ended_by_ippon) == [
        RefereeingRule.IPPON_FOR_A_HOLD,
        in_force.rule,
        RefereeingRule.OSAEKOMI_TIME_CONTINUES,
    ]


def test_a_hold_broken_after_thirteen_seconds_is_awarded_waza_ari(
    two_waza_ari_and_three_yuko: ContestTimeline,
):
    """
    A hold broken by Toketa between the waza-ari and the ippon time scores waza-ari.
    """
    hold_score = two_waza_ari_and_three_yuko.events[-2]
    in_force = RefereeingParameter.OSAEKOMI_TIME_FOR_WAZA_ARI.value.value_on(
        day=two_waza_ari_and_three_yuko.contest_date
    )

    assert hold_score.awarding_rules(timeline=two_waza_ari_and_three_yuko) == [
        RefereeingRule.WAZA_ARI_FOR_A_HOLD,
        in_force.rule,
        RefereeingRule.OSAEKOMI_TIME_CONTINUES,
    ]


def test_a_hold_score_above_its_osaekomi_time_is_refused(
    hold_scored_above_its_osaekomi_time: ContestTimeline,
):
    """
    A hold of seven seconds scores yuko, so a waza-ari given for it is not awarded.
    """
    waza_ari = hold_scored_above_its_osaekomi_time.events[-1]

    with pytest.raises(HoldScoreDisagreesWithOsaekomiTime):
        waza_ari.awarding_rules(timeline=hold_scored_above_its_osaekomi_time)


def test_a_hold_scores_for_the_holding_athlete(
    white_competitor: Competitor, blue_competitor: Competitor
):
    """
    The athlete held cannot be given the score of the hold.
    """
    osaekomi = Osaekomi(
        announced_at=datetime.timedelta(seconds=40),
        holding_athlete=white_competitor.athlete,
    )

    with pytest.raises(HoldScoreForTheHeldAthlete):
        HoldScore(
            announced_at=datetime.timedelta(seconds=60),
            athlete=blue_competitor.athlete,
            technical_score=TechnicalScore.IPPON,
            osaekomi=osaekomi,
        )


@pytest.mark.parametrize(
    "technical_score",
    [TechnicalScore.IPPON, TechnicalScore.WAZA_ARI, TechnicalScore.YUKO],
)
def test_a_hold_earns_the_highest_score_whose_osaekomi_time_it_reaches(
    technical_score: TechnicalScore, contest_date: datetime.date
):
    """
    A hold lasting exactly a score's least osaekomi time on the contest date earns that
    score.
    """
    least_time = technical_score.least_osaekomi_time.value.value_on(
        day=contest_date
    ).value
    assert (
        TechnicalScore.earned_by_osaekomi_time(
            osaekomi_time=least_time, day=contest_date
        )
        == technical_score
    )


def test_a_hold_shorter_than_every_osaekomi_time_earns_nothing(
    contest_date: datetime.date,
):
    """
    A hold shorter than the least osaekomi time of yuko earns no score.
    """
    yuko_time = TechnicalScore.YUKO.least_osaekomi_time.value.value_on(
        day=contest_date
    ).value
    assert (
        TechnicalScore.earned_by_osaekomi_time(
            osaekomi_time=yuko_time - datetime.timedelta(milliseconds=1),
            day=contest_date,
        )
        is None
    )


# %% chokes and armlocks


def test_giving_up_is_awarded_ippon(choke_given_up: ContestTimeline):
    """
    An athlete who gives up to a choke gives the opponent ippon by the ippon evaluation
    in ne-waza.
    """
    giving_up = choke_given_up.events[1]

    assert giving_up.technical_score is TechnicalScore.IPPON
    assert giving_up.awarding_rules(timeline=choke_given_up) == [
        RefereeingRule.IPPON_FOR_GIVING_UP
    ]


def test_loss_of_consciousness_is_awarded_ippon(
    choke_given_up: ContestTimeline, white_competitor: Competitor
):
    """
    An athlete who loses consciousness to a choke gives the opponent ippon.
    """
    loss_of_consciousness = LossOfConsciousnessScore(
        announced_at=datetime.timedelta(seconds=75),
        athlete=white_competitor.athlete,
    )

    assert loss_of_consciousness.technical_score is TechnicalScore.IPPON
    assert loss_of_consciousness.awarding_rules(timeline=choke_given_up) == [
        RefereeingRule.IPPON_FOR_LOSS_OF_CONSCIOUSNESS
    ]
