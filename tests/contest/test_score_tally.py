"""
An athlete's standing technical scores at a moment: their counts, and ippon by an ippon
score or by a second waza-ari.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import TechnicalScore
from judo_rules_as_code.contest.exceptions import (
    HoldScoredTwice,
    ScoreCancellationRuleIsUnsettled,
)
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% waza-ari accumulation


def test_a_second_waza_ari_is_ippon(
    two_waza_ari_and_three_yuko: ContestTimeline, white_competitor: Competitor
):
    """
    The throw's waza-ari and the hold's waza-ari make waza-ari-awasete-ippon, named with
    the provisions that awarded both.
    """
    timeline = two_waza_ari_and_three_yuko
    throw, hold_score = timeline.events[2], timeline.events[-2]

    tally = timeline.score_tally(
        athlete=white_competitor.athlete, moment=timeline.events[-1].announced_at
    )
    ippon = tally.ippon()

    assert ippon.scores == [throw, hold_score]
    assert ippon.rules == [
        *throw.awarding_rules(timeline=timeline),
        *hold_score.awarding_rules(timeline=timeline),
        RefereeingRule.WAZA_ARI_AWASETE_IPPON,
    ]


def test_one_waza_ari_is_not_ippon(
    two_waza_ari_and_three_yuko: ContestTimeline, white_competitor: Competitor
):
    """
    Before the hold scores, the athlete in white has one waza-ari and no ippon.
    """
    timeline = two_waza_ari_and_three_yuko
    osaekomi = timeline.events[7]

    tally = timeline.score_tally(
        athlete=white_competitor.athlete, moment=osaekomi.announced_at
    )

    assert tally.ippon() is None
    assert tally.count(technical_score=TechnicalScore.WAZA_ARI).count == 1


def test_an_ippon_score_is_ippon(
    hold_ended_by_ippon: ContestTimeline, blue_competitor: Competitor
):
    """
    The ippon of a hold is ippon by the provisions that awarded it.
    """
    ippon_score = hold_ended_by_ippon.events[2]

    ippon = hold_ended_by_ippon.score_tally(
        athlete=blue_competitor.athlete, moment=ippon_score.announced_at
    ).ippon()

    assert ippon.scores == [ippon_score]
    assert ippon.rules == ippon_score.awarding_rules(timeline=hold_ended_by_ippon)


# %% yuko


def test_yuko_are_counted_without_adding_up_to_waza_ari(
    two_waza_ari_and_three_yuko: ContestTimeline, blue_competitor: Competitor
):
    """
    Three yuko count three, make no waza-ari and no ippon.
    """
    timeline = two_waza_ari_and_three_yuko
    yuko_scores = [timeline.events[1], timeline.events[5], timeline.events[6]]

    tally = timeline.score_tally(
        athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
    )
    yuko_count = tally.count(technical_score=TechnicalScore.YUKO)

    assert yuko_count.count == len(yuko_scores)
    assert yuko_count.rules == [
        RefereeingRule.YUKO_FOR_A_THROW,
        RefereeingRule.YUKO_SCORES_ARE_COUNTED,
    ]
    assert tally.count(technical_score=TechnicalScore.WAZA_ARI).count == 0
    assert tally.ippon() is None


# %% scores that cannot be tallied


def test_a_tally_before_a_cancellation_stands(
    waza_ari_replaced_by_yuko: ContestTimeline, white_competitor: Competitor
):
    """
    Before the waza-ari is cancelled, it counts.
    """
    cancellation = waza_ari_replaced_by_yuko.events[4]

    tally = waza_ari_replaced_by_yuko.score_tally(
        athlete=white_competitor.athlete,
        moment=cancellation.announced_at - datetime.timedelta(seconds=1),
    )

    assert tally.count(technical_score=TechnicalScore.WAZA_ARI).count == 1


def test_a_tally_across_a_cancelled_score_is_unsettled(
    waza_ari_replaced_by_yuko: ContestTimeline, white_competitor: Competitor
):
    """
    The paragraph of the cancellation gesture is not settled, so no tally names it.
    """
    with pytest.raises(ScoreCancellationRuleIsUnsettled):
        waza_ari_replaced_by_yuko.score_tally(
            athlete=white_competitor.athlete,
            moment=waza_ari_replaced_by_yuko.events[-1].announced_at,
        )


def test_one_hold_cannot_score_twice(
    hold_scored_twice: ContestTimeline, white_competitor: Competitor
):
    """
    A hold has the one score its osaekomi time gives.
    """
    with pytest.raises(HoldScoredTwice):
        hold_scored_twice.score_tally(
            athlete=white_competitor.athlete,
            moment=hold_scored_twice.events[-1].announced_at,
        )
