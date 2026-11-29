"""
The ways the refereeing rules let an athlete win a contest.
"""

from __future__ import annotations

from enum import Enum, auto

# %% winning methods


class WinningMethod(Enum):
    """
    How the winner of a contest won it.
    """

    IPPON = auto()
    """
    Ippon in regular time, by one score or by two waza-ari.
    """

    HANSOKU_MAKE = auto()
    """
    The opponent's hansoku-make, direct or by the shido limit.
    """

    FUSEN_GACHI = auto()
    """
    The opponent's default before the contest started.
    """

    KIKEN_GACHI = auto()
    """
    The opponent's withdrawal after the contest started.
    """

    TECHNICAL_SCORES_IN_REGULAR_TIME = auto()
    """
    Higher technical scores than the opponent's when regular time ended.
    """

    TECHNICAL_SCORE_IN_GOLDEN_SCORE = auto()
    """
    The first technical score of golden score.
    """
