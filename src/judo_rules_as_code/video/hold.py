"""
Holds the system announces itself from the athletes' body keypoints: Osaekomi when one
athlete holds the other as Article 17 words it, Toketa when the hold ends.
"""

from __future__ import annotations

import datetime
import math
from dataclasses import dataclass

from judo_rules_as_code.contest.event import TechnicalScore
from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.video.detection import PersonRole
from judo_rules_as_code.video.observation import ContestObservation
from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose
from judo_rules_as_code.video.recording import VideoStretch

# %% torso


@dataclass(frozen=True, kw_only=True)
class Torso:
    """
    The line from the middle of a person's shoulders to the middle of the hips.
    """

    shoulders_x: float
    """
    The column of the middle of the shoulders.
    """

    shoulders_y: float
    """
    The row of the middle of the shoulders.
    """

    hips_x: float
    """
    The column of the middle of the hips.
    """

    hips_y: float
    """
    The row of the middle of the hips.
    """

    @classmethod
    def from_pose(cls, *, pose: BodyPose, least_confidence: float) -> Torso | None:
        """
        :param pose: A person's body keypoints.
        :param least_confidence: The least confidence of each shoulder and hip.
        :return: The person's torso, ``None`` when a shoulder or hip is located below
            the least confidence.
        """
        corners = [
            pose.keypoint(body_keypoint=body_keypoint)
            for body_keypoint in (
                BodyKeypoint.LEFT_SHOULDER,
                BodyKeypoint.RIGHT_SHOULDER,
                BodyKeypoint.LEFT_HIP,
                BodyKeypoint.RIGHT_HIP,
            )
        ]
        if min(corner.confidence for corner in corners) < least_confidence:
            return None
        left_shoulder, right_shoulder, left_hip, right_hip = corners
        return cls(
            shoulders_x=(left_shoulder.x + right_shoulder.x) / 2,
            shoulders_y=(left_shoulder.y + right_shoulder.y) / 2,
            hips_x=(left_hip.x + right_hip.x) / 2,
            hips_y=(left_hip.y + right_hip.y) / 2,
        )

    @property
    def length(self) -> float:
        """
        The torso's length in pixels.
        """
        return math.dist(
            (self.shoulders_x, self.shoulders_y), (self.hips_x, self.hips_y)
        )

    @property
    def tilt_from_horizontal(self) -> float:
        """
        The torso's angle to the horizontal in degrees, 0 lying and 90 upright.
        """
        return math.degrees(
            math.atan2(
                abs(self.shoulders_y - self.hips_y), abs(self.shoulders_x - self.hips_x)
            )
        )

    @property
    def middle_x(self) -> float:
        """
        The column of the torso's middle.
        """
        return (self.shoulders_x + self.hips_x) / 2

    @property
    def middle_y(self) -> float:
        """
        The row of the torso's middle.
        """
        return (self.shoulders_y + self.hips_y) / 2


# %% one frame


@dataclass(kw_only=True)
class HoldClassifier:
    """
    Reads from one frame whether one athlete holds the other as Article 17 words it, the
    holder's box reaching higher than the held athlete's.
    """

    least_keypoint_confidence: float = 0.3
    """
    The least confidence of each shoulder and hip of both athletes.
    """

    greatest_lying_tilt: float = 35.0
    """
    The greatest tilt of the held athlete's torso from the horizontal, in degrees.
    """

    greatest_holding_tilt: float = 60.0
    """
    The greatest tilt of the holding athlete's torso from the horizontal, in degrees,
    for the holder not to stand upright.
    """

    least_face_confidence: float = 0.5
    """
    The least mean confidence of the held athlete's nose and eyes for the face to be up,
    and so the back down on the tatami.
    """

    greatest_covering_distance: float = 1.0
    """
    The greatest distance between the middles of the two torsos, in the held athlete's
    torso lengths, for the holder to cover the held athlete.
    """

    def holding_athlete(self, *, observation: ContestObservation) -> PersonRole | None:
        """
        :param observation: A frame of the contest.
        :return: The role of the athlete holding the other down, ``None`` when neither
            does.
        """
        poses = {
            PersonRole.ATHLETE_IN_BLUE: observation.athlete_in_blue_pose,
            PersonRole.ATHLETE_IN_WHITE: observation.athlete_in_white_pose,
        }
        athletes = {
            role: observation.people.person(role=role)
            for role in (PersonRole.ATHLETE_IN_BLUE, PersonRole.ATHLETE_IN_WHITE)
        }
        if None in poses.values() or None in athletes.values():
            return None
        for holder, held in (
            (PersonRole.ATHLETE_IN_BLUE, PersonRole.ATHLETE_IN_WHITE),
            (PersonRole.ATHLETE_IN_WHITE, PersonRole.ATHLETE_IN_BLUE),
        ):
            box_on_top = (
                athletes[holder].bounding_box.top < athletes[held].bounding_box.top
            )
            if box_on_top and self._holds(
                holder_pose=poses[holder], held_pose=poses[held]
            ):
                return holder
        return None

    def _holds(self, *, holder_pose: BodyPose, held_pose: BodyPose) -> bool:
        """
        :param holder_pose: The keypoints of the athlete who may hold.
        :param held_pose: The keypoints of the athlete who may be held.
        :return: Whether the held athlete lies with the face up and the holder is on
            and over them, not upright.
        """
        holder = Torso.from_pose(
            pose=holder_pose, least_confidence=self.least_keypoint_confidence
        )
        held = Torso.from_pose(
            pose=held_pose, least_confidence=self.least_keypoint_confidence
        )
        if holder is None or held is None or held.length == 0:
            return False
        face_confidence = (
            sum(
                held_pose.keypoint(body_keypoint=body_keypoint).confidence
                for body_keypoint in (
                    BodyKeypoint.NOSE,
                    BodyKeypoint.LEFT_EYE,
                    BodyKeypoint.RIGHT_EYE,
                )
            )
            / 3
        )
        covering_distance = (
            math.dist(
                (holder.middle_x, holder.middle_y), (held.middle_x, held.middle_y)
            )
            / held.length
        )
        return (
            held.tilt_from_horizontal <= self.greatest_lying_tilt
            and face_confidence >= self.least_face_confidence
            and holder.tilt_from_horizontal <= self.greatest_holding_tilt
            and holder.middle_y < held.middle_y
            and covering_distance <= self.greatest_covering_distance
        )


# %% holds


@dataclass(frozen=True, kw_only=True)
class DetectedHold:
    """
    A hold the system announces itself: Osaekomi at its start, Toketa at its end.
    """

    holding_athlete: PersonRole
    """
    The athlete holding.
    """

    start: datetime.timedelta
    """
    The video time of the first frame showing the hold, when Osaekomi is announced.
    """

    end: datetime.timedelta
    """
    The video time of the last frame showing the hold, when Toketa is announced.
    """

    def earned_score(self, *, day: datetime.date) -> TechnicalScore | None:
        """
        :param day: The day of the contest.
        :return: The score the hold earns by its time, ``None`` when none.
        """
        return TechnicalScore.earned_by_osaekomi_time(
            osaekomi_time=self.end - self.start, day=day
        )

    @property
    def checked_rules(self) -> list[RefereeingRule]:
        """
        The conditions of Article 17 the hold was read against.
        """
        return [
            RefereeingRule.OSAEKOMI_IS_ANNOUNCED_FOR_A_HELD_BACK,
            RefereeingRule.HOLDER_ON_AND_OVER_THE_OPPONENT,
        ]

    @property
    def unchecked_rules(self) -> list[RefereeingRule]:
        """
        The conditions of Article 17 the keypoints cannot show and the hold was not read
        against.
        """
        return [RefereeingRule.HOLDER_FREE_OF_THE_OPPONENTS_LEGS]


@dataclass(kw_only=True)
class HoldDetector:
    """
    Finds the holds over a stretch of video.
    """

    classifier: HoldClassifier
    """
    Reads a hold from one frame.
    """

    least_duration: datetime.timedelta = datetime.timedelta(seconds=1)
    """
    The least time from the first to the last frame showing a hold for it to be one.
    """

    greatest_gap: datetime.timedelta = datetime.timedelta(milliseconds=500)
    """
    The longest time between two frames showing the same athlete holding for them to be
    one hold.
    """

    def detect_holds(
        self, *, observations: list[ContestObservation]
    ) -> list[DetectedHold]:
        """
        :param observations: The frames, in the order of their video times.
        :return: The holds, in the order they start.
        """
        holds = [
            DetectedHold(holding_athlete=holder, start=stretch.start, end=stretch.end)
            for holder in (PersonRole.ATHLETE_IN_BLUE, PersonRole.ATHLETE_IN_WHITE)
            for stretch in VideoStretch.split_into_stretches(
                video_times=[
                    observation.video_time
                    for observation in observations
                    if self.classifier.holding_athlete(observation=observation)
                    == holder
                ],
                greatest_gap=self.greatest_gap,
            )
            if stretch.end - stretch.start >= self.least_duration
        ]
        return sorted(holds, key=lambda hold: hold.start)
