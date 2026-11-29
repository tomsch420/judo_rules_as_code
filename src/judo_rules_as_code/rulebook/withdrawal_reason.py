"""
The reasons an athlete loses a contest without it being decided on the tatami, each with
the rule that says so.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.rulebook.winning_method import WinningMethod

# %% start of the contest


class ContestStart(Enum):
    """
    Whether a contest has started, which decides between fusen-gachi and kiken-gachi.
    """

    NOT_YET_STARTED = auto()
    """
    Before the first Hajime.
    """

    ALREADY_STARTED = auto()
    """
    From the first Hajime on.
    """

    @property
    def winning_method(self) -> WinningMethod:
        """
        How the opponent of an athlete who withdraws at this point wins.
        """
        return {
            ContestStart.NOT_YET_STARTED: WinningMethod.FUSEN_GACHI,
            ContestStart.ALREADY_STARTED: WinningMethod.KIKEN_GACHI,
        }[self]


# %% withdrawal reasons


@dataclass(frozen=True)
class WithdrawalReasonDefinition:
    """
    A reason for losing a contest as the refereeing rules define it.
    """

    rule: RefereeingRule
    """
    The rule by which the athlete loses for the reason.
    """

    possible_at: frozenset[ContestStart]
    """
    Whether the reason can arise before the contest starts, after, or both.
    """


class WithdrawalReason(WithdrawalReasonDefinition, Enum):
    """
    Why an athlete does not appear, withdraws or cannot continue, and so loses.
    """

    ABSENCE = (
        RefereeingRule.FUSEN_GACHI,
        frozenset({ContestStart.NOT_YET_STARTED}),
    )
    """
    The athlete does not appear within 30 seconds of the last call.
    """

    WITHDRAWAL_FOR_ANY_REASON = (
        RefereeingRule.KIKEN_GACHI,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete withdraws during the contest.
    """

    REFUSAL_FOR_HYGIENE = (
        RefereeingRule.REFUSAL_FOR_HYGIENE,
        frozenset({ContestStart.NOT_YET_STARTED, ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete will not comply with the hygiene, hair and head cover requirements.
    """

    LOST_CONTACT_LENS = (
        RefereeingRule.LOST_CONTACT_LENS,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete cannot go on without a contact lens lost during the contest.
    """

    DECLINING_GOLDEN_SCORE = (
        RefereeingRule.KIKEN_GACHI_FOR_DECLINING_GOLDEN_SCORE,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete declines to take part in golden score.
    """

    INJURY_CAUSED_BY_THE_INJURED_ATHLETE = (
        RefereeingRule.INJURY_CAUSED_BY_THE_INJURED_ATHLETE,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete cannot continue after an injury they caused themselves.
    """

    INJURY_OF_UNDETERMINED_CAUSE = (
        RefereeingRule.INJURY_OF_UNDETERMINED_CAUSE,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete cannot continue after an injury whose cause cannot be determined.
    """

    SICKNESS = (
        RefereeingRule.SICKNESS,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete is taken sick and cannot continue.
    """

    DOCTOR_ADVISES_THE_ATHLETE_CANNOT_CONTINUE = (
        RefereeingRule.DOCTOR_ADVISES_THE_ATHLETE_CANNOT_CONTINUE,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The doctor examines the athlete and advises that they cannot continue.
    """

    ATHLETE_ASKS_FOR_THE_DOCTOR = (
        RefereeingRule.ATHLETE_ASKS_FOR_THE_DOCTOR,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete asks the referee to call the doctor.
    """

    DOCTOR_ASKS_TO_ATTEND = (
        RefereeingRule.DOCTOR_ASKS_TO_ATTEND,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete's doctor asks to attend to them.
    """

    THIRD_TREATMENT_OF_A_BLEEDING_INJURY = (
        RefereeingRule.THIRD_TREATMENT_OF_A_BLEEDING_INJURY,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete needs treatment of a bleeding injury a third time.
    """

    VOMITING = (
        RefereeingRule.VOMITING,
        frozenset({ContestStart.ALREADY_STARTED}),
    )
    """
    The athlete vomits.
    """
