"""
The referee's announcements in a contest, each a fact of the moment it was made.
"""

from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, StrEnum, auto

from krrood.patterns.classproperty import classproperty
from typing_extensions import TYPE_CHECKING

from judo_rules_as_code.contest.athlete import Athlete
from judo_rules_as_code.contest.exceptions import (
    AnnouncementOutOfOrder,
    CancellationBeforeOpinion,
    ContinuationAfterSlightInfringementIsUnsettled,
    HoldScoreDisagreesWithOsaekomiTime,
    HoldScoreForTheHeldAthlete,
    ImpossibleWithdrawalReason,
    RegularTimeEndedEarly,
    ShidoForGraveInfringement,
)
from judo_rules_as_code.contest.outcome import ContestOutcome
from judo_rules_as_code.rulebook.prohibited_act import (
    CompetitionContinuation,
    PenaltyGroup,
    ProhibitedAct,
)
from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter
from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.rulebook.winning_method import WinningMethod
from judo_rules_as_code.rulebook.withdrawal_reason import (
    ContestStart,
    WithdrawalReason,
)

if TYPE_CHECKING:
    from judo_rules_as_code.contest.timeline import ContestTimeline

# %% scores


class TechnicalScore(StrEnum):
    """
    A score the referee gives for a technique, valued as the referee announces it and
    declared from the highest to the lowest.
    """

    IPPON = "ippon"
    """
    The score that wins the contest.
    """

    WAZA_ARI = "waza-ari"
    """
    The score below ippon.
    """

    YUKO = "yuko"
    """
    The score below waza-ari.
    """

    @property
    def least_osaekomi_time(self) -> RefereeingParameter:
        """
        The osaekomi time from which a hold scores this score.
        """
        return {
            TechnicalScore.IPPON: RefereeingParameter.OSAEKOMI_TIME_FOR_IPPON,
            TechnicalScore.WAZA_ARI: RefereeingParameter.OSAEKOMI_TIME_FOR_WAZA_ARI,
            TechnicalScore.YUKO: RefereeingParameter.OSAEKOMI_TIME_FOR_YUKO,
        }[self]

    @classmethod
    def earned_by_osaekomi_time(
        cls, *, osaekomi_time: datetime.timedelta, day: datetime.date
    ) -> TechnicalScore | None:
        """
        :param osaekomi_time: How long a hold lasted.
        :param day: The day of the contest.
        :return: The highest score whose least osaekomi time in force on the day the
            hold reached, ``None`` when it reached none.
        """
        return next(
            (
                technical_score
                for technical_score in cls
                if technical_score.least_osaekomi_time.value.value_on(day=day).value
                <= osaekomi_time
            ),
            None,
        )


# %% phases


class ContestPhase(Enum):
    """
    Whether the contest runs, and if not, which announcement it waits for.
    """

    WAITING = auto()
    """
    Before the first Hajime, or stopped by Mate until Hajime.
    """

    RUNNING = auto()
    """
    Running, so the contest time counts.
    """

    HELD = auto()
    """
    Stopped by Sono-mama with the athletes held in their positions until Yoshi.
    """

    FINISHED = auto()
    """
    Ended by Sore-made, until a Hajime starts golden score.
    """


# %% events


@dataclass(frozen=True, kw_only=True)
class RefereeEvent(ABC):
    """
    An announcement of the referee, never changed once made.
    """

    announced_at: datetime.timedelta
    """
    The real time of the announcement, on a clock that never stops and that every event
    of the contest is measured on.
    """

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        :return: The rule by which the announcement ends a running osaekomi, ``None``
            when it does not end one.
        """
        return None

    def named_athletes(self) -> frozenset[Athlete]:
        """
        :return: The athletes the announcement names, none for an announcement to
            the contest as a whole.
        """
        return frozenset()

    def decided_outcome(self, *, timeline: ContestTimeline) -> ContestOutcome | None:
        """
        :param timeline: The contest the announcement is made in, undecided before it.
        :return: The outcome the announcement decides the contest with, ``None`` when
            it does not decide it.
        """
        return None


@dataclass(frozen=True, kw_only=True)
class ClockAnnouncement(RefereeEvent, ABC):
    """
    An announcement that starts, stops or ends the contest.
    """

    @classproperty
    @abstractmethod
    def phases_before(cls) -> frozenset[ContestPhase]:
        """
        The phases the announcement may be made in.
        """

    @classproperty
    @abstractmethod
    def phase_after(cls) -> ContestPhase:
        """
        The phase the contest is in once the announcement is made.
        """

    @classproperty
    @abstractmethod
    def rule(cls) -> RefereeingRule:
        """
        The rule by which the announcement starts, stops or ends the contest.
        """

    def phase_following(self, *, phase: ContestPhase) -> ContestPhase:
        """
        :param phase: The phase the contest is in when the announcement is made.
        :return: The phase the announcement puts the contest in.
        :raises AnnouncementOutOfOrder: When the announcement cannot be made in it.
        """
        if phase not in self.phases_before:
            raise AnnouncementOutOfOrder(announcement=self, phase=phase)
        return self.phase_after


@dataclass(frozen=True, kw_only=True)
class Hajime(ClockAnnouncement):
    """
    Hajime!, which starts the contest, recommences it after Mate, or starts golden
    score after Sore-made.
    """

    @classproperty
    def phases_before(cls) -> frozenset[ContestPhase]:
        return frozenset({ContestPhase.WAITING, ContestPhase.FINISHED})

    @classproperty
    def phase_after(cls) -> ContestPhase:
        return ContestPhase.RUNNING

    @classproperty
    def rule(cls) -> RefereeingRule:
        return RefereeingRule.APPLICATION_OF_MATE


@dataclass(frozen=True, kw_only=True)
class Mate(ClockAnnouncement):
    """
    Mate!, which stops the contest until Hajime.
    """

    @classproperty
    def phases_before(cls) -> frozenset[ContestPhase]:
        return frozenset({ContestPhase.RUNNING, ContestPhase.HELD})

    @classproperty
    def phase_after(cls) -> ContestPhase:
        return ContestPhase.WAITING

    @classproperty
    def rule(cls) -> RefereeingRule:
        return RefereeingRule.APPLICATION_OF_MATE

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        Mate ends a running osaekomi, as :meth:`RefereeEvent.osaekomi_ending_rule`
        asks.
        """
        return RefereeingRule.OSAEKOMI_TIME_CONTINUES


@dataclass(frozen=True, kw_only=True)
class SonoMama(ClockAnnouncement):
    """
    Sono-mama!, which stops the contest in ne-waza with the athletes held in their
    positions until Yoshi.
    """

    @classproperty
    def phases_before(cls) -> frozenset[ContestPhase]:
        return frozenset({ContestPhase.RUNNING})

    @classproperty
    def phase_after(cls) -> ContestPhase:
        return ContestPhase.HELD

    @classproperty
    def rule(cls) -> RefereeingRule:
        return RefereeingRule.SONO_MAMA_STOPS_THE_CONTEST


@dataclass(frozen=True, kw_only=True)
class Yoshi(ClockAnnouncement):
    """
    Yoshi!, which recommences a contest stopped by Sono-mama.
    """

    @classproperty
    def phases_before(cls) -> frozenset[ContestPhase]:
        return frozenset({ContestPhase.HELD})

    @classproperty
    def phase_after(cls) -> ContestPhase:
        return ContestPhase.RUNNING

    @classproperty
    def rule(cls) -> RefereeingRule:
        return RefereeingRule.YOSHI_RECOMMENCES_THE_CONTEST


@dataclass(frozen=True, kw_only=True)
class SoreMade(ClockAnnouncement):
    """
    Sore-made!, which ends the contest, or regular time before golden score.
    """

    @classproperty
    def phases_before(cls) -> frozenset[ContestPhase]:
        return frozenset(
            {ContestPhase.WAITING, ContestPhase.RUNNING, ContestPhase.HELD}
        )

    @classproperty
    def phase_after(cls) -> ContestPhase:
        return ContestPhase.FINISHED

    @classproperty
    def rule(cls) -> RefereeingRule:
        return RefereeingRule.END_OF_THE_CONTEST

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        Sore-made ends a running osaekomi with the contest, as
        :meth:`RefereeEvent.osaekomi_ending_rule` asks.
        """
        return RefereeingRule.END_OF_THE_CONTEST

    def decided_outcome(self, *, timeline: ContestTimeline) -> ContestOutcome | None:
        """
        Sore-made at the end of regular time gives the contest to the athlete with the
        higher technical scores, more waza-ari first, then more yuko; equal scores
        leave it to golden score, as :meth:`RefereeEvent.decided_outcome` asks.

        :raises RegularTimeEndedEarly: When regular time is not yet up.
        """
        if timeline.golden_score_start(moment=self.announced_at) is not None:
            return None
        regular_time = timeline.regular_time()
        contest_time = timeline.contest_time(moment=self.announced_at).duration
        if contest_time < regular_time.value:
            raise RegularTimeEndedEarly(
                sore_made=self,
                contest_time=contest_time,
                regular_time=regular_time.value,
            )
        winner, loser = sorted(
            (
                timeline.score_tally(
                    athlete=competitor.athlete, moment=self.announced_at
                )
                for competitor in (timeline.first_called, timeline.second_called)
            ),
            key=lambda tally: tally.counts_by_technical_score(),
            reverse=True,
        )
        if winner.counts_by_technical_score() == loser.counts_by_technical_score():
            return None
        yuko_stand = any(
            tally.matching_scores(technical_score=TechnicalScore.YUKO)
            for tally in (winner, loser)
        )
        rules = [rule for decided in winner.decided_scores for rule in decided.rules]
        rules += [RefereeingRule.YUKO_SCORES_ARE_COUNTED] if yuko_stand else []
        rules += [
            RefereeingRule.END_OF_THE_CONTEST,
            RefereeingRule.SORE_MADE_AT_THE_END_OF_REGULAR_TIME,
            regular_time.rule,
        ]
        return ContestOutcome(
            winner=winner.athlete,
            winning_method=WinningMethod.TECHNICAL_SCORES_IN_REGULAR_TIME,
            decided_at=self.announced_at,
            rules=list(dict.fromkeys(rules)),
        )


@dataclass(frozen=True, kw_only=True)
class Osaekomi(RefereeEvent):
    """
    Osaekomi!, which starts the osaekomi time of a hold.
    """

    holding_athlete: Athlete
    """
    The athlete applying the osaekomi-waza.
    """

    def named_athletes(self) -> frozenset[Athlete]:
        """
        The athlete :attr:`holding_athlete`, as :meth:`RefereeEvent.named_athletes` asks.
        """
        return frozenset({self.holding_athlete})


@dataclass(frozen=True, kw_only=True)
class Toketa(RefereeEvent):
    """
    Toketa!, by which the referee announces that the hold is broken.
    """

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        Toketa ends a running osaekomi, as :meth:`RefereeEvent.osaekomi_ending_rule`
        asks.
        """
        return RefereeingRule.OSAEKOMI_TIME_CONTINUES


@dataclass(frozen=True, kw_only=True)
class MedicalCall(RefereeEvent):
    """
    The referee's call of the doctor to an athlete.
    """

    athlete: Athlete
    """
    The athlete the doctor is called to.
    """

    def named_athletes(self) -> frozenset[Athlete]:
        """
        The athlete :attr:`athlete`, as :meth:`RefereeEvent.named_athletes` asks.
        """
        return frozenset({self.athlete})


@dataclass(frozen=True, kw_only=True)
class Withdrawal(RefereeEvent):
    """
    The referee's decision that an athlete loses the contest without it being decided
    on the tatami, because they do not appear, withdraw or cannot continue.
    """

    athlete: Athlete
    """
    The athlete who loses.
    """

    reason: WithdrawalReason
    """
    Why the athlete loses.
    """

    def named_athletes(self) -> frozenset[Athlete]:
        """
        The athlete :attr:`athlete`, as :meth:`RefereeEvent.named_athletes` asks.
        """
        return frozenset({self.athlete})

    def decided_outcome(self, *, timeline: ContestTimeline) -> ContestOutcome | None:
        """
        The opponent wins by fusen-gachi before the first Hajime and by kiken-gachi
        after it, as :meth:`RefereeEvent.decided_outcome` asks.

        :raises ImpossibleWithdrawalReason: When the reason cannot arise at that point.
        """
        started = any(
            isinstance(change.announcement, Hajime)
            for change in timeline.phase_changes(moment=self.announced_at)
        )
        contest_start = (
            ContestStart.ALREADY_STARTED if started else ContestStart.NOT_YET_STARTED
        )
        if contest_start not in self.reason.possible_at:
            raise ImpossibleWithdrawalReason(
                withdrawal=self, contest_start=contest_start
            )
        winning_method = contest_start.winning_method
        ending_rules = (
            [RefereeingRule.SORE_MADE_AT_KIKEN_GACHI]
            if winning_method is WinningMethod.KIKEN_GACHI
            else []
        )
        return ContestOutcome(
            winner=timeline.opponent(athlete=self.athlete),
            winning_method=winning_method,
            decided_at=self.announced_at,
            rules=[self.reason.rule, *ending_rules],
        )


# %% expressed opinions


@dataclass(frozen=True, kw_only=True)
class ExpressedOpinion(RefereeEvent):
    """
    A score or penalty the referee gives an athlete, which a cancellation can withdraw.
    """

    athlete: Athlete
    """
    The athlete the opinion is given to.
    """

    def named_athletes(self) -> frozenset[Athlete]:
        """
        The athlete :attr:`athlete`, as :meth:`RefereeEvent.named_athletes` asks.
        """
        return frozenset({self.athlete})


@dataclass(frozen=True, kw_only=True)
class Score(ExpressedOpinion, ABC):
    """
    A technical score given to an athlete, for the action that earned it.
    """

    technical_score: TechnicalScore
    """
    The score the referee announces.
    """

    @abstractmethod
    def awarding_rules(self, *, timeline: ContestTimeline) -> list[RefereeingRule]:
        """
        :param timeline: The contest the score is given in.
        :return: The rules that award the score for its action, each named once.
        """

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        Ippon ends a running osaekomi, any lower score does not, as
        :meth:`RefereeEvent.osaekomi_ending_rule` asks.
        """
        if self.technical_score is not TechnicalScore.IPPON:
            return None
        return RefereeingRule.OSAEKOMI_TIME_CONTINUES

    def decided_outcome(self, *, timeline: ContestTimeline) -> ContestOutcome | None:
        """
        Any score in golden score decides the contest, a score in regular time only
        when it makes ippon, as :meth:`RefereeEvent.decided_outcome` asks.
        """
        if timeline.golden_score_start(moment=self.announced_at) is not None:
            return ContestOutcome(
                winner=self.athlete,
                winning_method=WinningMethod.TECHNICAL_SCORE_IN_GOLDEN_SCORE,
                decided_at=self.announced_at,
                rules=list(
                    dict.fromkeys(
                        self.awarding_rules(timeline=timeline)
                        + [RefereeingRule.SORE_MADE_AT_A_SCORE_IN_GOLDEN_SCORE]
                    )
                ),
            )
        ippon = timeline.score_tally(
            athlete=self.athlete, moment=self.announced_at
        ).ippon()
        if ippon is None or ippon.scores[-1] != self:
            return None
        return ContestOutcome(
            winner=self.athlete,
            winning_method=WinningMethod.IPPON,
            decided_at=self.announced_at,
            rules=list(
                dict.fromkeys(
                    ippon.rules
                    + [
                        RefereeingRule.SORE_MADE_AT_IPPON,
                        RefereeingRule.WINNER_BY_IPPON,
                    ]
                )
            ),
        )


@dataclass(frozen=True, kw_only=True)
class ThrowScore(Score):
    """
    A score for a throw, or a counter to one, in tachi-waza.
    """

    def awarding_rules(self, *, timeline: ContestTimeline) -> list[RefereeingRule]:
        return [
            {
                TechnicalScore.IPPON: RefereeingRule.IPPON_FOR_A_THROW,
                TechnicalScore.WAZA_ARI: RefereeingRule.WAZA_ARI_FOR_A_THROW,
                TechnicalScore.YUKO: RefereeingRule.YUKO_FOR_A_THROW,
            }[self.technical_score]
        ]


@dataclass(frozen=True, kw_only=True)
class HoldScore(Score):
    """
    A score for a hold, which its osaekomi time decides.
    """

    osaekomi: Osaekomi
    """
    The Osaekomi that started the hold.
    """

    def __post_init__(self) -> None:
        """
        :raises HoldScoreForTheHeldAthlete: When the score is given to the athlete
            held rather than to the one holding.
        """
        if self.athlete != self.osaekomi.holding_athlete:
            raise HoldScoreForTheHeldAthlete(score=self)

    def awarding_rules(self, *, timeline: ContestTimeline) -> list[RefereeingRule]:
        """
        Names the osaekomi time in force on the contest date and the rule bounding the
        hold as well, and the rule of a hold running when regular time is up or started
        in golden score, as :meth:`Score.awarding_rules` asks.

        :raises HoldScoreDisagreesWithOsaekomiTime: When the osaekomi time by the
            score's announcement earns another score or none.
        """
        osaekomi_time = timeline.osaekomi_time(
            osaekomi=self.osaekomi, moment=self.announced_at
        )
        earned = TechnicalScore.earned_by_osaekomi_time(
            osaekomi_time=osaekomi_time.duration, day=timeline.contest_date
        )
        if earned is not self.technical_score:
            raise HoldScoreDisagreesWithOsaekomiTime(
                score=self, osaekomi_time=osaekomi_time.duration
            )
        evaluation = {
            TechnicalScore.IPPON: RefereeingRule.IPPON_FOR_A_HOLD,
            TechnicalScore.WAZA_ARI: RefereeingRule.WAZA_ARI_FOR_A_HOLD,
            TechnicalScore.YUKO: RefereeingRule.YUKO_FOR_A_HOLD,
        }[earned]
        expiry = timeline.regular_time_expiry()
        extending_rules = (
            [RefereeingRule.OSAEKOMI_EXTENDS_REGULAR_TIME]
            if expiry is not None
            and self.osaekomi.announced_at < expiry <= self.announced_at
            else []
        )
        golden_score_rules = (
            [RefereeingRule.YUKO_FOR_OSAEKOMI_IN_GOLDEN_SCORE]
            if timeline.golden_score_start(moment=self.osaekomi.announced_at)
            is not None
            else []
        )
        return [
            evaluation,
            earned.least_osaekomi_time.value.value_on(day=timeline.contest_date).rule,
            *osaekomi_time.rules,
            *extending_rules,
            *golden_score_rules,
        ]


@dataclass(frozen=True, kw_only=True)
class IpponScore(Score, ABC):
    """
    A score that can only be ippon.
    """

    technical_score: TechnicalScore = field(default=TechnicalScore.IPPON, init=False)
    """
    Ippon, the only score the action earns.
    """


@dataclass(frozen=True, kw_only=True)
class GivingUpScore(IpponScore):
    """
    The ippon of an athlete whose opponent gives up by tapping or saying Maitta.
    """

    def awarding_rules(self, *, timeline: ContestTimeline) -> list[RefereeingRule]:
        return [RefereeingRule.IPPON_FOR_GIVING_UP]


@dataclass(frozen=True, kw_only=True)
class LossOfConsciousnessScore(IpponScore):
    """
    The ippon of an athlete whose opponent loses consciousness.
    """

    def awarding_rules(self, *, timeline: ContestTimeline) -> list[RefereeingRule]:
        return [RefereeingRule.IPPON_FOR_LOSS_OF_CONSCIOUSNESS]


@dataclass(frozen=True, kw_only=True)
class Penalty(ExpressedOpinion, ABC):
    """
    A penalty given to an athlete for a prohibited act.
    """

    @abstractmethod
    def penalising_rules(self) -> list[RefereeingRule]:
        """
        :return: The rules that penalise the act, each named once.
        """

    def decided_outcome(self, *, timeline: ContestTimeline) -> ContestOutcome | None:
        """
        A penalty that makes hansoku-make gives the contest to the opponent, as
        :meth:`RefereeEvent.decided_outcome` asks.
        """
        hansoku_make = timeline.penalty_tally(
            athlete=self.athlete, moment=self.announced_at
        ).hansoku_make()
        if hansoku_make is None or hansoku_make.penalties()[-1] != self:
            return None
        return ContestOutcome(
            winner=timeline.opponent(athlete=self.athlete),
            winning_method=WinningMethod.HANSOKU_MAKE,
            decided_at=self.announced_at,
            rules=list(
                dict.fromkeys(
                    hansoku_make.rules() + [RefereeingRule.SORE_MADE_AT_HANSOKU_MAKE]
                )
            ),
        )


@dataclass(frozen=True, kw_only=True)
class Shido(Penalty):
    """
    A shido given to an athlete.
    """

    prohibited_act: ProhibitedAct | None = None
    """
    The act the shido is given for; ``None`` when the record does not give it.
    """

    def __post_init__(self) -> None:
        """
        :raises ShidoForGraveInfringement: When the act is penalised with hansoku-make.
        """
        if (
            self.prohibited_act is not None
            and self.prohibited_act.group is not PenaltyGroup.SLIGHT_INFRINGEMENT
        ):
            raise ShidoForGraveInfringement(shido=self)

    def penalising_rules(self) -> list[RefereeingRule]:
        """
        Names the act's rule after the rule of slight infringements, when the act is
        known, as :meth:`Penalty.penalising_rules` asks.
        """
        if self.prohibited_act is None:
            return [PenaltyGroup.SLIGHT_INFRINGEMENT.value]
        return [PenaltyGroup.SLIGHT_INFRINGEMENT.value, self.prohibited_act.rule]


@dataclass(frozen=True, kw_only=True)
class HansokuMake(Penalty):
    """
    A direct hansoku-make given to an athlete.
    """

    prohibited_act: ProhibitedAct
    """
    The act the hansoku-make is given for, which may be a slight infringement done in
    an obvious anti-sporting manner.
    """

    def penalising_rules(self) -> list[RefereeingRule]:
        """
        Names the act's group and the act; a slight infringement also by the rule that
        lets it be evaluated as hansoku-make, as :meth:`Penalty.penalising_rules` asks.
        """
        group = self.prohibited_act.group
        if group is PenaltyGroup.SLIGHT_INFRINGEMENT:
            return [
                RefereeingRule.SLIGHT_INFRINGEMENT_EVALUATED_AS_HANSOKU_MAKE,
                self.prohibited_act.rule,
            ]
        return [group.value, self.prohibited_act.rule]

    def continuation(self) -> CompetitionContinuation:
        """
        :return: Whether the athlete may continue in the competition.
        :raises ContinuationAfterSlightInfringementIsUnsettled: When the act is a
            slight infringement, for which the rulebook does not say.
        """
        continuation = self.prohibited_act.group.direct_hansoku_make_continuation
        if continuation is None:
            raise ContinuationAfterSlightInfringementIsUnsettled(hansoku_make=self)
        return continuation


# %% corrections


@dataclass(frozen=True, kw_only=True)
class Cancellation(RefereeEvent):
    """
    The cancellation of an expressed opinion, which withdraws it from the moment of
    the cancellation on; a corrected opinion given in its place follows as an event of
    its own.
    """

    cancelled: ExpressedOpinion
    """
    The opinion withdrawn, which stays in the timeline as the referee first gave it.
    """

    def __post_init__(self) -> None:
        """
        :raises CancellationBeforeOpinion: When the opinion was given after the
            cancellation.
        """
        if self.cancelled.announced_at > self.announced_at:
            raise CancellationBeforeOpinion(cancellation=self)
