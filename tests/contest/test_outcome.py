"""
The outcome of a contest: who won, how, when it was decided and by which rules, derived
from its timeline.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import (
    Hajime,
    Mate,
    SoreMade,
    TechnicalScore,
    ThrowScore,
    Withdrawal,
)
from judo_rules_as_code.contest.exceptions import (
    ImpossibleWithdrawalReason,
    RegularTimeEndedEarly,
    SimultaneousDecisions,
)
from judo_rules_as_code.contest.outcome import ContestOutcome
from judo_rules_as_code.contest.timeline import ContestTimeline
from judo_rules_as_code.rulebook.age_category import AgeCategory
from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.rulebook.winning_method import WinningMethod
from judo_rules_as_code.rulebook.withdrawal_reason import WithdrawalReason

# %% fusen-gachi and kiken-gachi


def test_an_absent_opponent_loses_by_fusen_gachi(
    absent_at_the_last_call: ContestTimeline,
    white_competitor: Competitor,
):
    """
    The athlete in blue does not appear: the athlete in white wins by fusen-gachi when
    the 30 seconds are up.
    """
    absence = absent_at_the_last_call.events[0]

    outcome = absent_at_the_last_call.outcome(moment=absence.announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.FUSEN_GACHI,
        decided_at=absence.announced_at,
        rules=[RefereeingRule.FUSEN_GACHI],
    )


def test_an_injury_of_ones_own_making_loses_by_kiken_gachi(
    injured_by_their_own_action: ContestTimeline,
    white_competitor: Competitor,
):
    """
    The athlete in blue cannot continue after injuring themselves: the athlete in white
    wins by kiken-gachi, which Sore-made follows.
    """
    timeline = injured_by_their_own_action
    withdrawal = timeline.events[2]

    outcome = timeline.outcome(moment=timeline.events[-1].announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.KIKEN_GACHI,
        decided_at=withdrawal.announced_at,
        rules=[
            RefereeingRule.INJURY_CAUSED_BY_THE_INJURED_ATHLETE,
            RefereeingRule.SORE_MADE_AT_KIKEN_GACHI,
        ],
    )


@pytest.mark.parametrize(
    "events_before, winning_method",
    [
        ([], WinningMethod.FUSEN_GACHI),
        (
            [Hajime(announced_at=datetime.timedelta(seconds=0))],
            WinningMethod.KIKEN_GACHI,
        ),
    ],
)
def test_a_refusal_for_hygiene_loses_by_default_or_withdrawal(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
    events_before: list[Hajime],
    winning_method: WinningMethod,
):
    """
    An athlete refused for hygiene loses by fusen-gachi before the contest starts and by
    kiken-gachi after.
    """
    refusal = Withdrawal(
        announced_at=datetime.timedelta(seconds=10),
        athlete=blue_competitor.athlete,
        reason=WithdrawalReason.REFUSAL_FOR_HYGIENE,
    )
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[*events_before, refusal],
    )

    outcome = timeline.outcome(moment=refusal.announced_at)

    assert (outcome.winner, outcome.winning_method) == (
        white_competitor.athlete,
        winning_method,
    )


def test_absence_after_the_start_is_impossible(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    An athlete who was there for Hajime cannot fail to appear.
    """
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Withdrawal(
                announced_at=datetime.timedelta(seconds=20),
                athlete=blue_competitor.athlete,
                reason=WithdrawalReason.ABSENCE,
            ),
        ],
    )

    with pytest.raises(ImpossibleWithdrawalReason):
        timeline.outcome(moment=timeline.events[-1].announced_at)


def test_declining_golden_score_loses_by_kiken_gachi(
    golden_score_declined: ContestTimeline, white_competitor: Competitor
):
    """
    The athlete in blue declines golden score after a contest without a score.
    """
    timeline = golden_score_declined
    refusal = timeline.events[-1]

    outcome = timeline.outcome(moment=refusal.announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.KIKEN_GACHI,
        decided_at=refusal.announced_at,
        rules=[
            RefereeingRule.KIKEN_GACHI_FOR_DECLINING_GOLDEN_SCORE,
            RefereeingRule.SORE_MADE_AT_KIKEN_GACHI,
        ],
    )


# %% ippon and hansoku-make


def test_ippon_decides_the_contest(
    ippon_by_a_throw: ContestTimeline, white_competitor: Competitor
):
    """
    The ippon throw ends the contest; the Sore-made that follows long before the time is
    up changes nothing.
    """
    timeline = ippon_by_a_throw
    ippon = timeline.events[1]

    outcome = timeline.outcome(moment=timeline.events[-1].announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.IPPON,
        decided_at=ippon.announced_at,
        rules=[
            RefereeingRule.IPPON_FOR_A_THROW,
            RefereeingRule.SORE_MADE_AT_IPPON,
            RefereeingRule.WINNER_BY_IPPON,
        ],
    )


def test_a_contest_is_undecided_before_its_ippon(ippon_by_a_throw: ContestTimeline):
    """
    Before the ippon throw nothing has decided the contest.
    """
    ippon = ippon_by_a_throw.events[1]

    assert (
        ippon_by_a_throw.outcome(
            moment=ippon.announced_at - datetime.timedelta(seconds=1)
        )
        is None
    )


def test_the_third_shido_gives_the_opponent_the_contest(
    three_shido: ContestTimeline,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    The third shido of the athlete in blue is hansoku-make: the athlete in white wins at
    that shido, by the rules of the hansoku-make and Sore-made.
    """
    third_shido = three_shido.events[8]
    hansoku_make = three_shido.penalty_tally(
        athlete=blue_competitor.athlete, moment=third_shido.announced_at
    ).hansoku_make()

    outcome = three_shido.outcome(moment=three_shido.events[-1].announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.HANSOKU_MAKE,
        decided_at=third_shido.announced_at,
        rules=[*hansoku_make.rules(), RefereeingRule.SORE_MADE_AT_HANSOKU_MAKE],
    )


def test_two_decisions_at_one_moment_are_refused(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    Two ippon announced at one moment leave the contest undecided.
    """
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=40),
                athlete=white_competitor.athlete,
                technical_score=TechnicalScore.IPPON,
            ),
            ThrowScore(
                announced_at=datetime.timedelta(seconds=40),
                athlete=blue_competitor.athlete,
                technical_score=TechnicalScore.IPPON,
            ),
        ],
    )

    with pytest.raises(SimultaneousDecisions):
        timeline.outcome(moment=timeline.events[-1].announced_at)


# %% end of regular time


def test_waza_ari_outscores_any_number_of_yuko(
    waza_ari_against_two_yuko: ContestTimeline,
    white_competitor: Competitor,
):
    """
    At the end of regular time, the waza-ari of the athlete in white beats the two yuko
    of the athlete in blue, which do not add up to waza-ari.
    """
    timeline = waza_ari_against_two_yuko
    sore_made = timeline.events[-1]

    outcome = timeline.outcome(moment=sore_made.announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.TECHNICAL_SCORES_IN_REGULAR_TIME,
        decided_at=sore_made.announced_at,
        rules=[
            RefereeingRule.WAZA_ARI_FOR_A_THROW,
            RefereeingRule.YUKO_SCORES_ARE_COUNTED,
            RefereeingRule.END_OF_THE_CONTEST,
            RefereeingRule.SORE_MADE_AT_THE_END_OF_REGULAR_TIME,
            RefereeingRule.DURATION_OF_THE_CONTEST,
        ],
    )


def test_more_yuko_win(
    two_yuko_against_one: ContestTimeline, blue_competitor: Competitor
):
    """
    At the end of regular time, the two yuko of the athlete in blue beat the one of the
    athlete in white.
    """
    sore_made = two_yuko_against_one.events[-1]

    outcome = two_yuko_against_one.outcome(moment=sore_made.announced_at)

    assert (outcome.winner, outcome.winning_method) == (
        blue_competitor.athlete,
        WinningMethod.TECHNICAL_SCORES_IN_REGULAR_TIME,
    )


def test_sore_made_before_the_time_is_up_is_refused(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    A Sore-made after three of the four minutes ends nothing the timeline shows.
    """
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            Mate(announced_at=datetime.timedelta(seconds=150)),
            Hajime(announced_at=datetime.timedelta(seconds=170)),
            SoreMade(announced_at=datetime.timedelta(seconds=200)),
        ],
    )

    with pytest.raises(RegularTimeEndedEarly):
        timeline.outcome(moment=timeline.events[-1].announced_at)


def test_a_hold_running_at_the_time_signal_extends_regular_time(
    hold_extending_regular_time: ContestTimeline,
    white_competitor: Competitor,
):
    """
    The hold started five seconds before the time is up scores waza-ari after it, and
    the score decides the contest by Article 8.4.
    """
    timeline = hold_extending_regular_time
    sore_made = timeline.events[-1]

    outcome = timeline.outcome(moment=sore_made.announced_at)

    assert outcome == ContestOutcome(
        winner=white_competitor.athlete,
        winning_method=WinningMethod.TECHNICAL_SCORES_IN_REGULAR_TIME,
        decided_at=sore_made.announced_at,
        rules=[
            RefereeingRule.WAZA_ARI_FOR_A_HOLD,
            RefereeingRule.OSAEKOMI_TIME_FOR_WAZA_ARI,
            RefereeingRule.OSAEKOMI_TIME_CONTINUES,
            RefereeingRule.OSAEKOMI_EXTENDS_REGULAR_TIME,
            RefereeingRule.END_OF_THE_CONTEST,
            RefereeingRule.SORE_MADE_AT_THE_END_OF_REGULAR_TIME,
            RefereeingRule.DURATION_OF_THE_CONTEST,
        ],
    )


# %% golden score


def test_equal_scores_at_the_end_of_regular_time_leave_the_contest_open(
    golden_score_won_by_a_yuko: ContestTimeline,
):
    """
    A waza-ari each when the time is up: the contest goes on into golden score.
    """
    end_of_regular_time = golden_score_won_by_a_yuko.events[3]

    assert (
        golden_score_won_by_a_yuko.outcome(moment=end_of_regular_time.announced_at)
        is None
    )


def test_the_first_score_in_golden_score_decides_the_contest(
    golden_score_won_by_a_yuko: ContestTimeline, blue_competitor: Competitor
):
    """
    The yuko of the athlete in blue in golden score wins the contest.
    """
    timeline = golden_score_won_by_a_yuko
    yuko = timeline.events[5]

    outcome = timeline.outcome(moment=timeline.events[-1].announced_at)

    assert outcome == ContestOutcome(
        winner=blue_competitor.athlete,
        winning_method=WinningMethod.TECHNICAL_SCORE_IN_GOLDEN_SCORE,
        decided_at=yuko.announced_at,
        rules=[
            RefereeingRule.YUKO_FOR_A_THROW,
            RefereeingRule.SORE_MADE_AT_A_SCORE_IN_GOLDEN_SCORE,
            RefereeingRule.GOLDEN_SCORE_AFTER_EQUAL_SCORES,
            RefereeingRule.GOLDEN_SCORE_PERIOD,
        ],
    )


def test_a_hold_in_golden_score_scores_yuko_after_five_seconds(
    hold_in_golden_score: ContestTimeline,
):
    """
    The yuko for a hold started in golden score is awarded by Article 13.4 d) as well.
    """
    timeline = hold_in_golden_score
    yuko = timeline.events[4]

    assert yuko.awarding_rules(timeline=timeline) == [
        RefereeingRule.YUKO_FOR_A_HOLD,
        RefereeingRule.OSAEKOMI_TIME_FOR_YUKO,
        RefereeingRule.END_OF_THE_CONTEST,
        RefereeingRule.YUKO_FOR_OSAEKOMI_IN_GOLDEN_SCORE,
    ]
