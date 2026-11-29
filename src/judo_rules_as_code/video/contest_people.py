"""
The referee and the two athletes of the contest a video shows, picked from everyone the
detector finds in its frames.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field

from judo_rules_as_code.video.detection import DetectedPerson, PersonRole

# %% people of one frame


@dataclass(frozen=True, kw_only=True)
class ContestPeopleInFrame:
    """
    The contest's referee and athletes in one frame, each ``None`` while out of view.
    """

    video_time: datetime.timedelta
    """
    The moment of the frame.
    """

    referee: DetectedPerson | None
    """
    The contest's referee.
    """

    athlete_in_blue: DetectedPerson | None
    """
    The contest's athlete in blue.
    """

    athlete_in_white: DetectedPerson | None
    """
    The contest's athlete in white.
    """

    def person(self, *, role: PersonRole) -> DetectedPerson | None:
        """
        :param role: The role asked for.
        :return: The contest's person in that role in this frame.
        """
        return {
            PersonRole.REFEREE: self.referee,
            PersonRole.ATHLETE_IN_BLUE: self.athlete_in_blue,
            PersonRole.ATHLETE_IN_WHITE: self.athlete_in_white,
        }[role]


# %% picking


@dataclass(frozen=True, kw_only=True)
class Sighting:
    """
    A person kept for a role, at the last moment they were seen.
    """

    video_time: datetime.timedelta
    """
    The moment of the frame the person was last kept in.
    """

    person: DetectedPerson
    """
    The person as detected then.
    """


@dataclass(kw_only=True)
class ContestPeopleTracker:
    """
    Follows the contest's referee and athletes through consecutive frames.

    For each role it keeps the person who overlaps the one last kept most. While the one
    last kept is briefly undetected it keeps nobody; otherwise it takes the largest of
    the role in view, as the camera follows the contest.
    """

    least_overlap: float = 0.3
    """
    The least intersection over union with the person last kept for a person to be taken
    as the same.
    """

    longest_absence: datetime.timedelta = datetime.timedelta(milliseconds=500)
    """
    The longest a person kept may go undetected before another of the role is taken.
    """

    last_sightings: dict[PersonRole, Sighting] = field(default_factory=dict, init=False)
    """
    For each role, the person last kept.
    """

    def follow(
        self, *, video_time: datetime.timedelta, people: list[DetectedPerson]
    ) -> ContestPeopleInFrame:
        """
        :param video_time: The moment of the frame, later than the frame before.
        :param people: Everyone the detector found in the frame.
        :return: The contest's people in the frame.
        """
        kept = {
            role: self._pick(role=role, video_time=video_time, people=people)
            for role in PersonRole
        }
        for role, person in kept.items():
            if person is not None:
                self.last_sightings[role] = Sighting(
                    video_time=video_time, person=person
                )
        return ContestPeopleInFrame(
            video_time=video_time,
            referee=kept[PersonRole.REFEREE],
            athlete_in_blue=kept[PersonRole.ATHLETE_IN_BLUE],
            athlete_in_white=kept[PersonRole.ATHLETE_IN_WHITE],
        )

    def _pick(
        self,
        *,
        role: PersonRole,
        video_time: datetime.timedelta,
        people: list[DetectedPerson],
    ) -> DetectedPerson | None:
        """
        :param role: The role to pick a person for.
        :param video_time: The moment of the frame.
        :param people: Everyone the detector found in the frame.
        :return: The contest's person in that role, ``None`` if they are not in view.
        """
        candidates = [person for person in people if person.role == role]
        if not candidates:
            return None
        sighting = self.last_sightings.get(role)
        if sighting is None:
            return max(candidates, key=lambda candidate: candidate.bounding_box.area)
        same = max(
            candidates,
            key=lambda candidate: candidate.bounding_box.intersection_over_union(
                other=sighting.person.bounding_box
            ),
        )
        overlap = same.bounding_box.intersection_over_union(
            other=sighting.person.bounding_box
        )
        if overlap >= self.least_overlap:
            return same
        if video_time - sighting.video_time <= self.longest_absence:
            return None
        return max(candidates, key=lambda candidate: candidate.bounding_box.area)
