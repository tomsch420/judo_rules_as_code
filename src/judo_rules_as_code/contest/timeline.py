"""
A contest as the timeline of the referee's announcements, from which its state at any
moment is derived.
"""

from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass, replace

from krrood.entity_query_language.factories import (
    add,
    alternative,
    an,
    and_,
    deduced_variable,
    entity,
    exists,
    inference,
    not_,
    refinement,
    variable,
)

from judo_rules_as_code.contest.athlete import Athlete, Competitor
from judo_rules_as_code.contest.event import (
    Cancellation,
    ClockAnnouncement,
    ContestPhase,
    ExpressedOpinion,
    HansokuMake,
    HoldScore,
    Osaekomi,
    Penalty,
    RefereeEvent,
    Score,
    Shido,
    SonoMama,
    TechnicalScore,
)
from judo_rules_as_code.contest.exceptions import (
    AthleteNotInContest,
    CompetitorsLookAlike,
    DirectHansokuMakeGivenTwice,
    EventsOutOfChronologicalOrder,
    HoldScoredTwice,
    OsaekomiAcrossSonoMamaIsUnsettled,
    OsaekomiNotYetAnnounced,
    PenaltyCancellationRuleIsUnsettled,
    ScoreCancellationRuleIsUnsettled,
    SimultaneousDecisions,
)
from judo_rules_as_code.contest.outcome import ContestOutcome
from judo_rules_as_code.rulebook.age_category import AgeCategory
from judo_rules_as_code.rulebook.dated_parameter import CountValue, DurationValue
from judo_rules_as_code.rulebook.prohibited_act import CompetitionContinuation
from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% derived durations


@dataclass(kw_only=True)
class DecidedDuration:
    """
    A length of time derived from a timeline, with the rules that decided it.
    """

    duration: datetime.timedelta
    """
    The length of time.
    """

    rules: list[RefereeingRule]
    """
    The rules that decided it, each named once.
    """


# %% score tally


@dataclass(kw_only=True)
class DecidedScore:
    """
    A standing score with the rules that award it.
    """

    score: Score
    """
    The score the referee gave.
    """

    rules: list[RefereeingRule]
    """
    The rules that award it, each named once.
    """


@dataclass(kw_only=True)
class DecidedCount:
    """
    A number of scores derived from a timeline, with the rules that decided it.
    """

    count: int
    """
    The number of scores.
    """

    rules: list[RefereeingRule]
    """
    The rules that decided it, each named once.
    """


@dataclass(kw_only=True)
class DecidedIppon:
    """
    The scores that give an athlete ippon, with the rules that decided it.
    """

    scores: list[Score]
    """
    The ippon score, or the two waza-ari that make ippon together.
    """

    rules: list[RefereeingRule]
    """
    The rules that decided it, each named once.
    """


@dataclass(kw_only=True)
class ScoreTally:
    """
    The technical scores of one athlete standing at a moment of a contest.
    """

    athlete: Athlete
    """
    The athlete the scores are given to.
    """

    decided_scores: list[DecidedScore]
    """
    The standing scores in the order they were given.
    """

    def matching_scores(self, *, technical_score: TechnicalScore) -> list[DecidedScore]:
        """
        :param technical_score: The score looked for.
        :return: The standing scores that are that score, in the order they were given.
        """
        return [
            decided
            for decided in self.decided_scores
            if decided.score.technical_score is technical_score
        ]

    def count(self, *, technical_score: TechnicalScore) -> DecidedCount:
        """
        :param technical_score: The score counted.
        :return: How many of the standing scores are that score; yuko are counted on
            their own, never adding up to waza-ari.
        """
        counted = self.matching_scores(technical_score=technical_score)
        counting_rules = (
            [RefereeingRule.YUKO_SCORES_ARE_COUNTED]
            if technical_score is TechnicalScore.YUKO
            else []
        )
        rules = [rule for decided in counted for rule in decided.rules]
        return DecidedCount(
            count=len(counted), rules=list(dict.fromkeys(rules + counting_rules))
        )

    def counts_by_technical_score(self) -> list[int]:
        """
        :return: The number of standing scores of each technical score, from the
            highest score to the lowest.
        """
        return [
            len(self.matching_scores(technical_score=technical_score))
            for technical_score in TechnicalScore
        ]

    def ippon(self) -> DecidedIppon | None:
        """
        :return: The first ippon among the standing scores, an ippon score or a second
            waza-ari; ``None`` when the athlete has none.
        """
        candidates = []
        ippon_scores = self.matching_scores(technical_score=TechnicalScore.IPPON)
        if ippon_scores:
            candidates.append(
                DecidedIppon(
                    scores=[ippon_scores[0].score], rules=ippon_scores[0].rules
                )
            )
        waza_ari_scores = self.matching_scores(technical_score=TechnicalScore.WAZA_ARI)[
            :2
        ]
        if len(waza_ari_scores) == 2:
            rules = [rule for decided in waza_ari_scores for rule in decided.rules]
            candidates.append(
                DecidedIppon(
                    scores=[decided.score for decided in waza_ari_scores],
                    rules=list(
                        dict.fromkeys(rules + [RefereeingRule.WAZA_ARI_AWASETE_IPPON])
                    ),
                )
            )
        if not candidates:
            return None
        return min(candidates, key=lambda ippon: ippon.scores[-1].announced_at)


# %% penalty tally


@dataclass(kw_only=True)
class DecidedContinuation:
    """
    Whether an athlete given hansoku-make may continue in the competition, with the
    rules that decided it.
    """

    continuation: CompetitionContinuation
    """
    Whether the athlete may continue.
    """

    rules: list[RefereeingRule]
    """
    The rules that decided it, each named once.
    """


@dataclass(kw_only=True)
class DecidedHansokuMake(ABC):
    """
    The hansoku-make of an athlete, by which the opponent wins the contest by ippon.
    """

    @abstractmethod
    def penalties(self) -> list[Penalty]:
        """
        :return: The penalties that make the hansoku-make, in the order they were given.
        """

    @abstractmethod
    def rules(self) -> list[RefereeingRule]:
        """
        :return: The rules that decided the hansoku-make, each named once.
        """

    @abstractmethod
    def continuation(self) -> DecidedContinuation:
        """
        :return: Whether the athlete may continue in the competition.
        """


@dataclass(kw_only=True)
class IndirectHansokuMake(DecidedHansokuMake):
    """
    The hansoku-make of an athlete whose standing shido reach the limit in force.
    """

    shido: list[Shido]
    """
    The shido up to and including the one that reaches the limit.
    """

    shido_limit: CountValue
    """
    The count of shido that is hansoku-make on the contest date.
    """

    def penalties(self) -> list[Penalty]:
        return list(self.shido)

    def rules(self) -> list[RefereeingRule]:
        rules = [rule for shido in self.shido for rule in shido.penalising_rules()]
        return list(
            dict.fromkeys(
                rules
                + [
                    self.shido_limit.rule,
                    RefereeingRule.INDIRECT_OR_DIRECT_HANSOKU_MAKE,
                ]
            )
        )

    def continuation(self) -> DecidedContinuation:
        return DecidedContinuation(
            continuation=CompetitionContinuation.MAY_CONTINUE,
            rules=[self.shido_limit.rule],
        )


@dataclass(kw_only=True)
class DirectHansokuMake(DecidedHansokuMake):
    """
    The hansoku-make of an athlete given a direct hansoku-make.
    """

    hansoku_make: HansokuMake
    """
    The direct hansoku-make.
    """

    def penalties(self) -> list[Penalty]:
        return [self.hansoku_make]

    def rules(self) -> list[RefereeingRule]:
        return list(
            dict.fromkeys(
                self.hansoku_make.penalising_rules()
                + [RefereeingRule.INDIRECT_OR_DIRECT_HANSOKU_MAKE]
            )
        )

    def continuation(self) -> DecidedContinuation:
        """
        :raises ContinuationAfterSlightInfringementIsUnsettled: When the hansoku-make
            is given for a slight infringement.
        """
        return DecidedContinuation(
            continuation=self.hansoku_make.continuation(),
            rules=[self.hansoku_make.prohibited_act.group.value],
        )


@dataclass(kw_only=True)
class PenaltyTally:
    """
    The penalties of one athlete standing at a moment of a contest.
    """

    athlete: Athlete
    """
    The athlete the penalties are given to.
    """

    shido: list[Shido]
    """
    The standing shido in the order they were given.
    """

    direct_hansoku_make: HansokuMake | None
    """
    The standing direct hansoku-make, ``None`` when there is none.
    """

    shido_limit: CountValue
    """
    The count of shido that is hansoku-make on the contest date.
    """

    @property
    def number_of_shido(self) -> int:
        """
        The number of standing shido.
        """
        return len(self.shido)

    @property
    def shido_reaching_the_limit(self) -> list[Shido]:
        """
        The standing shido up to and including the one that reaches the limit.
        """
        return self.shido[: self.shido_limit.value]

    def shido_count(self) -> DecidedCount:
        """
        :return: How many shido stand, with the rules that penalise each.
        """
        rules = [rule for shido in self.shido for rule in shido.penalising_rules()]
        return DecidedCount(count=len(self.shido), rules=list(dict.fromkeys(rules)))

    def hansoku_make(self) -> DecidedHansokuMake | None:
        """
        :return: The athlete's hansoku-make: by the shido limit, except where a direct
            hansoku-make stands, which takes priority; ``None`` when there is neither.
        """
        tally = variable(PenaltyTally, domain=[self])
        decision = deduced_variable(DecidedHansokuMake)
        direct_hansoku_make_stands = tally.direct_hansoku_make != None
        direct = inference(DirectHansokuMake)(hansoku_make=tally.direct_hansoku_make)
        query = an(
            entity(decision).where(tally.number_of_shido >= tally.shido_limit.value)
        )
        with query:
            add(
                decision,
                inference(IndirectHansokuMake)(
                    shido=tally.shido_reaching_the_limit, shido_limit=tally.shido_limit
                ),
            )
            with refinement(direct_hansoku_make_stands):
                add(decision, direct)
            with alternative(direct_hansoku_make_stands):
                add(decision, direct)
        return next(iter(query.tolist()), None)


# %% phase changes


@dataclass(kw_only=True)
class PhaseChange:
    """
    An announcement that moved the contest from one phase into another.
    """

    announcement: ClockAnnouncement
    """
    The announcement.
    """

    phase_before: ContestPhase
    """
    The phase the contest was in when the announcement was made.
    """

    phase_after: ContestPhase
    """
    The phase the announcement put the contest in.
    """


# %% timeline


@dataclass(kw_only=True)
class ContestTimeline:
    """
    The announcements of one contest; its time, holds and standing opinions at any
    moment are derived from them, never stored.
    """

    contest_date: datetime.date
    """
    The day of the contest, on which the rules in force are read.
    """

    age_category: AgeCategory
    """
    The age category of the competition, which decides how long regular time lasts.
    """

    events: list[RefereeEvent]
    """
    The announcements in the order they were made, corrections included.
    """

    first_called: Competitor
    """
    The competitor called first onto the contest area.
    """

    second_called: Competitor
    """
    The competitor called second.
    """

    def __post_init__(self) -> None:
        """
        :raises EventsOutOfChronologicalOrder: When an event precedes one given before
            it.
        :raises AnnouncementOutOfOrder: When an announcement cannot be made in the
            phase the contest is in.
        :raises CompetitorsLookAlike: When the competitors wear the same colours.
        :raises AthleteNotInContest: When an announcement names an athlete who does
            not compete in the contest.
        """
        if self.first_called.looks_like(other=self.second_called):
            raise CompetitorsLookAlike(
                first_called=self.first_called, second_called=self.second_called
            )
        competing = {self.first_called.athlete, self.second_called.athlete}
        for event in self.events:
            strangers = event.named_athletes() - competing
            if strangers:
                raise AthleteNotInContest(event=event, athlete=next(iter(strangers)))
        for earlier, later in zip(self.events, self.events[1:]):
            if later.announced_at < earlier.announced_at:
                raise EventsOutOfChronologicalOrder(earlier=earlier, later=later)
        if self.events:
            self.phase_changes(moment=self.events[-1].announced_at)

    def phase_changes(self, *, moment: datetime.timedelta) -> list[PhaseChange]:
        """
        :param moment: The real time up to which announcements count, inclusive.
        :return: The changes of phase announced by the moment, in order.
        :raises AnnouncementOutOfOrder: When an announcement cannot be made in the
            phase the contest is in.
        """
        changes = []
        phase = ContestPhase.WAITING
        for announcement in self.events:
            if announcement.announced_at > moment:
                break
            if not isinstance(announcement, ClockAnnouncement):
                continue
            following = announcement.phase_following(phase=phase)
            changes.append(
                PhaseChange(
                    announcement=announcement,
                    phase_before=phase,
                    phase_after=following,
                )
            )
            phase = following
        return changes

    def phase(self, *, moment: datetime.timedelta) -> ContestPhase:
        """
        :param moment: The real time asked for.
        :return: The phase the contest is in at the moment.
        """
        changes = self.phase_changes(moment=moment)
        if not changes:
            return ContestPhase.WAITING
        return changes[-1].phase_after

    def contest_time(self, *, moment: datetime.timedelta) -> DecidedDuration:
        """
        :param moment: The real time asked for.
        :return: The time the contest has run by the moment, golden score included.
        """
        duration = datetime.timedelta()
        rules: list[RefereeingRule] = []
        running_since = moment
        for change in self.phase_changes(moment=moment):
            bounds_running_time = ContestPhase.RUNNING in (
                change.phase_before,
                change.phase_after,
            )
            if bounds_running_time and change.announcement.rule not in rules:
                rules.append(change.announcement.rule)
            if change.phase_before is ContestPhase.RUNNING:
                duration += change.announcement.announced_at - running_since
            running_since = (
                change.announcement.announced_at
                if change.phase_after is ContestPhase.RUNNING
                else moment
            )
        duration += moment - running_since
        return DecidedDuration(duration=duration, rules=rules)

    def regular_time(self) -> DurationValue:
        """
        :return: The contest time of regular time in force for the age category on the
            contest date, with the rule that sets it.
        """
        return self.age_category.contest_duration.value.value_on(day=self.contest_date)

    def regular_time_expiry(self) -> datetime.timedelta | None:
        """
        :return: The real time at which the contest time reaches regular time, should
            the contest run on after its last announcement; ``None`` when the
            announcements stop it for good before.
        """
        if not self.events:
            return None
        regular_time = self.regular_time().value
        for change in self.phase_changes(moment=self.events[-1].announced_at):
            if change.phase_after is not ContestPhase.RUNNING:
                continue
            start = change.announcement.announced_at
            expiry = start + regular_time - self.contest_time(moment=start).duration
            if expiry < start:
                continue
            if self.contest_time(moment=expiry).duration == regular_time:
                return expiry
        return None

    def golden_score_start(
        self, *, moment: datetime.timedelta
    ) -> ClockAnnouncement | None:
        """
        :param moment: The real time asked for.
        :return: The Hajime that started golden score by the moment, ``None`` while the
            contest is in regular time.
        """
        return next(
            (
                change.announcement
                for change in self.phase_changes(moment=moment)
                if change.phase_before is ContestPhase.FINISHED
            ),
            None,
        )

    def opponent(self, *, athlete: Athlete) -> Athlete:
        """
        :param athlete: One of the contest's athletes.
        :return: The athlete competing against them.
        """
        if athlete == self.first_called.athlete:
            return self.second_called.athlete
        return self.first_called.athlete

    def outcome(self, *, moment: datetime.timedelta) -> ContestOutcome | None:
        """
        :param moment: The real time asked for.
        :return: The outcome the first deciding announcement by the moment gave the
            contest, naming golden score's rules when it was decided there; ``None``
            while the contest is undecided.
        :raises SimultaneousDecisions: When a score, penalty or withdrawal at the same
            moment would decide the contest as well.
        """
        announced = [event for event in self.events if event.announced_at <= moment]
        for index, event in enumerate(announced):
            outcome = event.decided_outcome(timeline=self)
            if outcome is None:
                continue
            rival = next(
                (
                    other
                    for other in announced[index + 1 :]
                    if other.announced_at == event.announced_at
                    and not isinstance(other, ClockAnnouncement)
                    and other.decided_outcome(timeline=self) is not None
                ),
                None,
            )
            if rival is not None:
                raise SimultaneousDecisions(first=event, second=rival)
            if self.golden_score_start(moment=outcome.decided_at) is None:
                return outcome
            return replace(
                outcome,
                rules=list(
                    dict.fromkeys(
                        outcome.rules
                        + [
                            RefereeingRule.GOLDEN_SCORE_AFTER_EQUAL_SCORES,
                            RefereeingRule.GOLDEN_SCORE_PERIOD,
                        ]
                    )
                ),
            )
        return None

    def osaekomi_time(
        self, *, osaekomi: Osaekomi, moment: datetime.timedelta
    ) -> DecidedDuration:
        """
        :param osaekomi: The hold asked about, one of :attr:`events`.
        :param moment: The real time asked for.
        :return: The time the hold has lasted by the moment.
        :raises OsaekomiNotYetAnnounced: When the moment precedes the hold.
        :raises OsaekomiAcrossSonoMamaIsUnsettled: When a Sono-mama falls in the hold.
        """
        if moment < osaekomi.announced_at:
            raise OsaekomiNotYetAnnounced(osaekomi=osaekomi, moment=moment)
        end = moment
        rule = RefereeingRule.OSAEKOMI_TIME_CONTINUES
        for event in self.events[self.events.index(osaekomi) + 1 :]:
            if event.announced_at > moment:
                break
            if isinstance(event, SonoMama):
                raise OsaekomiAcrossSonoMamaIsUnsettled(
                    osaekomi=osaekomi, sono_mama_announced_at=event.announced_at
                )
            ending_rule = event.osaekomi_ending_rule()
            if ending_rule is not None:
                end, rule = event.announced_at, ending_rule
                break
        return DecidedDuration(duration=end - osaekomi.announced_at, rules=[rule])

    def standing_opinions(
        self, *, moment: datetime.timedelta
    ) -> list[ExpressedOpinion]:
        """
        :param moment: The real time asked for.
        :return: The scores and penalties given by the moment and not cancelled by it,
            in the order they were given.
        """
        opinion = variable(ExpressedOpinion, domain=self.events)
        cancellation = variable(Cancellation, domain=self.events)
        standing = an(
            entity(opinion).where(
                opinion.announced_at <= moment,
                not_(
                    exists(
                        cancellation,
                        and_(
                            cancellation.cancelled == opinion,
                            cancellation.announced_at <= moment,
                        ),
                    )
                ),
            )
        )
        standing_events = list(standing.evaluate())
        return [event for event in self.events if event in standing_events]

    def score_tally(
        self, *, athlete: Athlete, moment: datetime.timedelta
    ) -> ScoreTally:
        """
        :param athlete: The athlete whose scores are tallied.
        :param moment: The real time asked for.
        :return: The athlete's scores standing at the moment, each with the rules that
            award it.
        :raises ScoreCancellationRuleIsUnsettled: When one of the athlete's scores is
            cancelled by the moment.
        :raises HoldScoredTwice: When one hold has more than one standing score.
        """
        cancellations = self.cancellations(
            athlete=athlete, moment=moment, opinion_type=Score
        )
        if cancellations:
            raise ScoreCancellationRuleIsUnsettled(cancellation=cancellations[0])
        scores = [
            opinion
            for opinion in self.standing_opinions(moment=moment)
            if isinstance(opinion, Score) and opinion.athlete == athlete
        ]
        hold_score_counts = Counter(
            score.osaekomi for score in scores if isinstance(score, HoldScore)
        )
        for osaekomi, score_count in hold_score_counts.items():
            if score_count > 1:
                raise HoldScoredTwice(osaekomi=osaekomi)
        return ScoreTally(
            athlete=athlete,
            decided_scores=[
                DecidedScore(score=score, rules=score.awarding_rules(timeline=self))
                for score in scores
            ],
        )

    def penalty_tally(
        self, *, athlete: Athlete, moment: datetime.timedelta
    ) -> PenaltyTally:
        """
        :param athlete: The athlete whose penalties are tallied.
        :param moment: The real time asked for.
        :return: The athlete's penalties standing at the moment, with the shido limit
            in force on the contest date.
        :raises PenaltyCancellationRuleIsUnsettled: When one of the athlete's
            penalties is cancelled by the moment.
        :raises DirectHansokuMakeGivenTwice: When more than one direct hansoku-make
            stands for the athlete.
        """
        cancellations = self.cancellations(
            athlete=athlete, moment=moment, opinion_type=Penalty
        )
        if cancellations:
            raise PenaltyCancellationRuleIsUnsettled(cancellation=cancellations[0])
        penalties = [
            opinion
            for opinion in self.standing_opinions(moment=moment)
            if isinstance(opinion, Penalty) and opinion.athlete == athlete
        ]
        direct = [penalty for penalty in penalties if isinstance(penalty, HansokuMake)]
        if len(direct) > 1:
            raise DirectHansokuMakeGivenTwice(athlete=athlete)
        return PenaltyTally(
            athlete=athlete,
            shido=[penalty for penalty in penalties if isinstance(penalty, Shido)],
            direct_hansoku_make=next(iter(direct), None),
            shido_limit=RefereeingParameter.SHIDO_COUNT_FOR_HANSOKU_MAKE.value.value_on(
                day=self.contest_date
            ),
        )

    def cancellations(
        self,
        *,
        athlete: Athlete,
        moment: datetime.timedelta,
        opinion_type: type[ExpressedOpinion],
    ) -> list[Cancellation]:
        """
        :param athlete: The athlete whose opinions are looked at.
        :param moment: The real time up to which cancellations count, inclusive.
        :param opinion_type: The kind of opinion looked for, such as a score.
        :return: The cancellations by the moment of the athlete's opinions of that
            kind, in order.
        """
        return [
            event
            for event in self.events
            if event.announced_at <= moment
            and isinstance(event, Cancellation)
            and isinstance(event.cancelled, opinion_type)
            and event.cancelled.athlete == athlete
        ]
