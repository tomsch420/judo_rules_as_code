"""
The referee's announcements in a contest, each a fact of the moment it was made.
"""

from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, StrEnum, auto

from krrood.patterns.classproperty import classproperty

from judo_rules_as_code.contest.athlete import Athlete
from judo_rules_as_code.contest.exceptions import (
    AnnouncementOutOfOrder,
    CancellationBeforeOpinion,
)
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% scores


class TechnicalScore(StrEnum):
    """
    A score the referee gives for a technique, valued as the referee announces it.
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
class Score(ExpressedOpinion):
    """
    A technical score given to an athlete.
    """

    technical_score: TechnicalScore
    """
    The score the referee announces.
    """

    def osaekomi_ending_rule(self) -> RefereeingRule | None:
        """
        Ippon ends a running osaekomi, any lower score does not, as
        :meth:`RefereeEvent.osaekomi_ending_rule` asks.
        """
        if self.technical_score is not TechnicalScore.IPPON:
            return None
        return RefereeingRule.OSAEKOMI_TIME_CONTINUES


@dataclass(frozen=True, kw_only=True)
class Shido(ExpressedOpinion):
    """
    A shido given to an athlete.
    """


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
