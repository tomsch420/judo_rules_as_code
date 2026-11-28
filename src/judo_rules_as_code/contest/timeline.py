"""
A contest as the timeline of the referee's announcements, from which its state at any
moment is derived.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from krrood.entity_query_language.factories import (
    an,
    and_,
    entity,
    exists,
    not_,
    variable,
)

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import (
    Cancellation,
    ClockAnnouncement,
    ContestPhase,
    ExpressedOpinion,
    Osaekomi,
    RefereeEvent,
    SonoMama,
)
from judo_rules_as_code.contest.exceptions import (
    AthleteNotInContest,
    CompetitorsLookAlike,
    EventsOutOfChronologicalOrder,
    OsaekomiAcrossSonoMamaIsUnsettled,
    OsaekomiNotYetAnnounced,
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
