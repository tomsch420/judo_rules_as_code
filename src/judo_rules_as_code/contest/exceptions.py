"""
The exceptions raised when a contest timeline cannot be followed or a state cannot be
derived from it.
"""

from __future__ import annotations

import datetime
from abc import ABC
from dataclasses import dataclass

from krrood.exceptions import DataclassException
from typing_extensions import TYPE_CHECKING

if TYPE_CHECKING:
    from judo_rules_as_code.contest.athlete import Athlete, Competitor
    from judo_rules_as_code.contest.event import (
        Cancellation,
        ClockAnnouncement,
        ContestPhase,
        HansokuMake,
        HoldScore,
        Osaekomi,
        RefereeEvent,
        Shido,
        SoreMade,
        Withdrawal,
    )
    from judo_rules_as_code.rulebook.withdrawal_reason import ContestStart

# %% order of announcements


@dataclass(kw_only=True)
class AnnouncementOutOfOrder(DataclassException):
    """
    An announcement that cannot be made in the phase the contest is in.
    """

    announcement: ClockAnnouncement
    """
    The announcement made.
    """

    phase: ContestPhase
    """
    The phase the contest was in.
    """

    def error_message(self) -> str:
        return (
            f"{type(self.announcement).__name__} at {self.announcement.announced_at} "
            f"cannot be announced while the contest is {self.phase.name.lower()}."
        )

    def suggest_correction(self) -> str:
        return (
            "Check the timeline against the contest's record for a missing or "
            "misplaced announcement before it."
        )


@dataclass(kw_only=True)
class EventsOutOfChronologicalOrder(DataclassException):
    """
    A timeline whose events are not given in the order they were announced.
    """

    earlier: RefereeEvent
    """
    The event given first.
    """

    later: RefereeEvent
    """
    The event given after it, though announced before it.
    """

    def error_message(self) -> str:
        return (
            f"{type(self.later).__name__} at {self.later.announced_at} follows "
            f"{type(self.earlier).__name__} at {self.earlier.announced_at}."
        )

    def suggest_correction(self) -> str:
        return "Give the events in the order of their announcement times."


@dataclass(kw_only=True)
class AthleteNotInContest(DataclassException):
    """
    An announcement naming an athlete who does not compete in the contest.
    """

    event: RefereeEvent
    """
    The announcement.
    """

    athlete: Athlete
    """
    The athlete it names.
    """

    def error_message(self) -> str:
        return (
            f"{type(self.event).__name__} at {self.event.announced_at} names "
            f"{self.athlete.given_name} {self.athlete.family_name}, who does not "
            f"compete in the contest."
        )

    def suggest_correction(self) -> str:
        return "Name one of the contest's two competitors' athletes."


@dataclass(kw_only=True)
class CompetitorsLookAlike(DataclassException):
    """
    Two competitors of a contest in the same judogi and belt colour.
    """

    first_called: Competitor
    """
    The competitor called first.
    """

    second_called: Competitor
    """
    The competitor called second.
    """

    def error_message(self) -> str:
        return (
            f"Both competitors wear a {self.first_called.judogi_colour} judogi and "
            f"the belt {self.first_called.belt_colour}, so they cannot be told apart."
        )

    def suggest_correction(self) -> str:
        return "Give them judogi or belts of different colours."


@dataclass(kw_only=True)
class CancellationBeforeOpinion(DataclassException):
    """
    A cancellation announced before the opinion it withdraws.
    """

    cancellation: Cancellation
    """
    The cancellation.
    """

    def error_message(self) -> str:
        return (
            f"The cancellation at {self.cancellation.announced_at} precedes the "
            f"opinion it withdraws, given at {self.cancellation.cancelled.announced_at}."
        )

    def suggest_correction(self) -> str:
        return "Cancel the opinion the referee gave before the cancellation."


# %% osaekomi time


@dataclass(kw_only=True)
class OsaekomiNotYetAnnounced(DataclassException):
    """
    An osaekomi time asked for at a moment before its Osaekomi.
    """

    osaekomi: Osaekomi
    """
    The hold asked about.
    """

    moment: datetime.timedelta
    """
    The moment asked for.
    """

    def error_message(self) -> str:
        return (
            f"The osaekomi announced at {self.osaekomi.announced_at} has no time at "
            f"{self.moment}."
        )

    def suggest_correction(self) -> str:
        return "Ask for a moment at or after the Osaekomi."


@dataclass(kw_only=True)
class OsaekomiAcrossSonoMamaIsUnsettled(DataclassException):
    """
    An osaekomi time across a Sono-mama, which the refereeing rules do not say whether
    Sono-mama pauses.
    """

    osaekomi: Osaekomi
    """
    The hold asked about.
    """

    sono_mama_announced_at: datetime.timedelta
    """
    The moment of the Sono-mama during the hold.
    """

    def error_message(self) -> str:
        return (
            f"Whether the Sono-mama at {self.sono_mama_announced_at} pauses the "
            f"osaekomi announced at {self.osaekomi.announced_at} is not settled."
        )

    def suggest_correction(self) -> str:
        return (
            "Ask for a moment before the Sono-mama, or settle the reading with a "
            "referee or the International Judo Federation's text first."
        )


# %% scores


@dataclass(kw_only=True)
class HoldScoreDisagreesWithOsaekomiTime(DataclassException):
    """
    A score for a hold that is not the one its osaekomi time earns.
    """

    score: HoldScore
    """
    The score given.
    """

    osaekomi_time: datetime.timedelta
    """
    The time the hold had lasted by the score's announcement.
    """

    def error_message(self) -> str:
        return (
            f"The {self.score.technical_score} at {self.score.announced_at} is given "
            f"for a hold of {self.osaekomi_time}, which does not earn it."
        )

    def suggest_correction(self) -> str:
        return (
            "Check the Osaekomi, the announcement that ended the hold and the score "
            "against the contest's record."
        )


@dataclass(kw_only=True)
class HoldScoreForTheHeldAthlete(DataclassException):
    """
    A score for a hold given to the athlete held.
    """

    score: HoldScore
    """
    The score given.
    """

    def error_message(self) -> str:
        return (
            f"The {self.score.technical_score} at {self.score.announced_at} is given "
            f"to {self.score.athlete.given_name} {self.score.athlete.family_name}, "
            f"who is held by the Osaekomi at {self.score.osaekomi.announced_at}."
        )

    def suggest_correction(self) -> str:
        return "Give the score of a hold to the athlete holding."


@dataclass(kw_only=True)
class HoldScoredTwice(DataclassException):
    """
    One hold with more than one standing score.
    """

    osaekomi: Osaekomi
    """
    The Osaekomi that started the hold.
    """

    def error_message(self) -> str:
        return (
            f"The hold announced at {self.osaekomi.announced_at} has more than one "
            f"standing score."
        )

    def suggest_correction(self) -> str:
        return (
            "Give the hold the one score of its osaekomi time, cancelling any other "
            "given for it."
        )


@dataclass(kw_only=True)
class CancellationRuleIsUnsettled(DataclassException, ABC):
    """
    A tally across a cancelled opinion, which would have to name the paragraph of the
    cancellation gesture that the refereeing rules do not number.
    """

    cancellation: Cancellation
    """
    The cancellation of the opinion.
    """

    def error_message(self) -> str:
        return (
            f"The cancellation at {self.cancellation.announced_at} withdraws a "
            f"{type(self.cancellation.cancelled).__name__}, and which paragraph of "
            f"Article 4 cancels it is not settled."
        )

    def suggest_correction(self) -> str:
        return (
            "Ask for a moment before the cancellation, or settle the paragraph with "
            "the International Judo Federation's text first."
        )


@dataclass(kw_only=True)
class ScoreCancellationRuleIsUnsettled(CancellationRuleIsUnsettled):
    """
    A score tally across a cancelled score.
    """


@dataclass(kw_only=True)
class PenaltyCancellationRuleIsUnsettled(CancellationRuleIsUnsettled):
    """
    A penalty tally across a cancelled penalty.
    """


# %% penalties


@dataclass(kw_only=True)
class ShidoForGraveInfringement(DataclassException):
    """
    A shido given for an act the refereeing rules penalise with hansoku-make.
    """

    shido: Shido
    """
    The shido given.
    """

    def error_message(self) -> str:
        return (
            f"The shido at {self.shido.announced_at} is given for "
            f"{self.shido.prohibited_act.name}, which is penalised with hansoku-make."
        )

    def suggest_correction(self) -> str:
        return "Give a direct hansoku-make for the act, or check the act recorded."


@dataclass(kw_only=True)
class ContinuationAfterSlightInfringementIsUnsettled(DataclassException):
    """
    A direct hansoku-make for a slight infringement, after which the refereeing rules do
    not say whether the athlete may continue in the competition.
    """

    hansoku_make: HansokuMake
    """
    The hansoku-make given.
    """

    def error_message(self) -> str:
        return (
            f"Whether the athlete given hansoku-make at "
            f"{self.hansoku_make.announced_at} for "
            f"{self.hansoku_make.prohibited_act.name} may continue in the competition "
            f"is not settled."
        )

    def suggest_correction(self) -> str:
        return (
            "Settle the reading with a referee or the International Judo Federation's "
            "text first."
        )


@dataclass(kw_only=True)
class DirectHansokuMakeGivenTwice(DataclassException):
    """
    An athlete with more than one standing direct hansoku-make.
    """

    athlete: Athlete
    """
    The athlete penalised.
    """

    def error_message(self) -> str:
        return (
            f"{self.athlete.given_name} {self.athlete.family_name} has more than one "
            f"standing direct hansoku-make."
        )

    def suggest_correction(self) -> str:
        return (
            "Cancel all but one, or settle with a referee which one decides the "
            "athlete's continuation in the competition."
        )


# %% contest outcome


@dataclass(kw_only=True)
class ImpossibleWithdrawalReason(DataclassException):
    """
    A withdrawal for a reason that cannot arise before, or after, the contest started.
    """

    withdrawal: Withdrawal
    """
    The withdrawal announced.
    """

    contest_start: ContestStart
    """
    Whether the contest had started when it was announced.
    """

    def error_message(self) -> str:
        return (
            f"{self.withdrawal.reason.name.lower()} at "
            f"{self.withdrawal.announced_at} cannot happen when the contest has "
            f"{self.contest_start.name.lower().replace('_', ' ')}."
        )

    def suggest_correction(self) -> str:
        return (
            "Check the reason against the contest's record, or a Hajime missing or "
            "misplaced before the withdrawal."
        )


@dataclass(kw_only=True)
class RegularTimeEndedEarly(DataclassException):
    """
    A Sore-made ending regular time before its contest time is up, with nothing in the
    timeline deciding the contest earlier.
    """

    sore_made: SoreMade
    """
    The Sore-made announced.
    """

    contest_time: datetime.timedelta
    """
    The time the contest had run by the Sore-made.
    """

    regular_time: datetime.timedelta
    """
    The duration of regular time in force for the contest.
    """

    def error_message(self) -> str:
        return (
            f"Sore-made at {self.sore_made.announced_at} ends regular time after "
            f"{self.contest_time} of {self.regular_time}, and nothing before it "
            f"decides the contest."
        )

    def suggest_correction(self) -> str:
        return (
            "Check the timeline against the contest's record for a missing score, "
            "penalty or withdrawal, or a misplaced Mate or Hajime."
        )


@dataclass(kw_only=True)
class SimultaneousDecisions(DataclassException):
    """
    Two announcements at one moment that would each decide the contest.
    """

    first: RefereeEvent
    """
    The announcement given first.
    """

    second: RefereeEvent
    """
    The announcement given at the same moment after it.
    """

    def error_message(self) -> str:
        return (
            f"{type(self.first).__name__} and {type(self.second).__name__} at "
            f"{self.first.announced_at} each decide the contest."
        )

    def suggest_correction(self) -> str:
        return (
            "Simultaneous decisions are not derived yet; check the record for which "
            "announcement came first."
        )
