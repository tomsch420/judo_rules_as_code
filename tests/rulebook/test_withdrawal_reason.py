"""
The reasons for losing a contest off the tatami, each traced to its rule.
"""

from __future__ import annotations

from judo_rules_as_code.rulebook.rule import ArticleNumber
from judo_rules_as_code.rulebook.winning_method import WinningMethod
from judo_rules_as_code.rulebook.withdrawal_reason import (
    ContestStart,
    WithdrawalReason,
)

# %% withdrawal reasons


def test_every_reason_is_a_rule_on_ending_a_contest_or_on_withdrawal_or_injury():
    """
    Each reason's rule belongs to Article 13 (golden score), 19 or 20.
    """
    assert {reason.rule.article for reason in WithdrawalReason} == {
        ArticleNumber(levels=(13,)),
        ArticleNumber(levels=(19,)),
        ArticleNumber(levels=(20,)),
    }


def test_only_absence_and_refusal_for_hygiene_can_precede_the_start():
    """
    An athlete can only lose by fusen-gachi by not appearing or by being refused for
    hygiene.
    """
    assert {
        reason
        for reason in WithdrawalReason
        if ContestStart.NOT_YET_STARTED in reason.possible_at
    } == {WithdrawalReason.ABSENCE, WithdrawalReason.REFUSAL_FOR_HYGIENE}


def test_the_start_of_the_contest_decides_between_default_and_withdrawal():
    """
    Before the start the opponent wins by fusen-gachi, after it by kiken-gachi.
    """
    assert {start: start.winning_method for start in ContestStart} == {
        ContestStart.NOT_YET_STARTED: WinningMethod.FUSEN_GACHI,
        ContestStart.ALREADY_STARTED: WinningMethod.KIKEN_GACHI,
    }
