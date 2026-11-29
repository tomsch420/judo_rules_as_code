"""
The outcome of a contest, derived from its timeline with the rules that decided it.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from judo_rules_as_code.contest.athlete import Athlete
from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.rulebook.winning_method import WinningMethod

# %% contest outcome


@dataclass(kw_only=True)
class ContestOutcome:
    """
    The winner of a contest, how and when they won, and every rule that decided it.
    """

    winner: Athlete
    """
    The athlete who won the contest.
    """

    winning_method: WinningMethod
    """
    How the winner won.
    """

    decided_at: datetime.timedelta
    """
    The real time of the announcement that decided the contest.
    """

    rules: list[RefereeingRule]
    """
    The rules that decided the contest, each named once.
    """
