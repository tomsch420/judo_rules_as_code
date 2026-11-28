"""
The exceptions raised when a contest timeline cannot be followed or a state cannot be
derived from it.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from krrood.exceptions import DataclassException
from typing_extensions import TYPE_CHECKING

if TYPE_CHECKING:
    from judo_rules_as_code.contest.event import (
        AthleteMarking,
        Cancellation,
        ClockAnnouncement,
        ContestPhase,
        Osaekomi,
        RefereeEvent,
    )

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
class AthleteColourNotInMarking(DataclassException):
    """
    An announcement naming an athlete by a colour neither athlete of the contest wears.
    """

    event: RefereeEvent
    """
    The announcement.
    """

    marking: AthleteMarking
    """
    The marking of the contest.
    """

    def error_message(self) -> str:
        return (
            f"{type(self.event).__name__} at {self.event.announced_at} names "
            f"{sorted(self.event.athlete_colours() - self.marking.colours)}, which a "
            f"contest marked by {self.marking.name.lower()} does not use."
        )

    def suggest_correction(self) -> str:
        return (
            "Give the timeline the marking its tournament uses, or name the athlete by "
            "one of its colours."
        )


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
