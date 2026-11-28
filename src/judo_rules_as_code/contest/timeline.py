"""
A contest as the timeline of the referee's announcements, from which its state at any
moment is derived.
"""

from __future__ import annotations

import datetime
from collections import Counter
from dataclasses import dataclass

from krrood.entity_query_language.factories import (
    an,
    and_,
    entity,
    exists,
    not_,
    variable,
)

from judo_rules_as_code.contest.athlete import Athlete, Competitor
from judo_rules_as_code.contest.event import (
    Cancellation,
    ClockAnnouncement,
    ContestPhase,
    ExpressedOpinion,
    HoldScore,
    Osaekomi,
    RefereeEvent,
    Score,
    SonoMama,
    TechnicalScore,
)
from judo_rules_as_code.contest.exceptions import (
    AthleteNotInContest,
    CompetitorsLookAlike,
    EventsOutOfChronologicalOrder,
    HoldScoredTwice,
    OsaekomiAcrossSonoMamaIsUnsettled,
    OsaekomiNotYetAnnounced,
    ScoreCancellationRuleIsUnsettled,
)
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
        for event in self.events:
            if event.announced_at > moment:
                break
            if (
                isinstance(event, Cancellation)
                and isinstance(event.cancelled, Score)
                and event.cancelled.athlete == athlete
            ):
                raise ScoreCancellationRuleIsUnsettled(cancellation=event)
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
