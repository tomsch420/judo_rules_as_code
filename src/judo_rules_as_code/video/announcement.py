"""
The referee's announcements estimated from a contest video: each arm signal matched to
the gesture of the refereeing rules it shows, with what in the video decided it.
"""

from __future__ import annotations

import datetime
from collections import Counter
from dataclasses import dataclass, field

from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.video.contest_people import ContestPeopleInFrame
from judo_rules_as_code.video.detection import DetectedPerson, PersonRole
from judo_rules_as_code.video.hand import HandPose, HandShape, HandShapeClassifier
from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose
from judo_rules_as_code.video.referee_signal import (
    ArmPosture,
    ArmPostureClassifier,
    ArmSide,
    RefereePose,
    RefereeSignal,
    RefereeSignalDetector,
)

# %% observations


@dataclass(frozen=True, kw_only=True)
class ContestObservation:
    """
    What one frame shows of the contest: its people and the referee's pose.
    """

    people: ContestPeopleInFrame
    """
    The contest's referee and athletes in the frame.
    """

    referee_pose: BodyPose | None
    """
    The referee's keypoints, ``None`` while the referee is out of view.
    """

    left_hand: HandPose | None = None
    """
    The keypoints of the referee's left hand, ``None`` when not located.
    """

    right_hand: HandPose | None = None
    """
    The keypoints of the referee's right hand, ``None`` when not located.
    """

    def hand(self, *, arm: ArmSide) -> HandPose | None:
        """
        :param arm: The arm whose hand is asked for.
        :return: The keypoints of the referee's hand on that arm.
        """
        return {ArmSide.LEFT: self.left_hand, ArmSide.RIGHT: self.right_hand}[arm]

    @property
    def video_time(self) -> datetime.timedelta:
        """
        The moment of the frame.
        """
        return self.people.video_time


# %% announcements


@dataclass(frozen=True, kw_only=True)
class DetectedAnnouncement:
    """
    An announcement estimated from the referee's arm signal, not given by the referee's
    record.
    """

    gesture: RefereeingRule
    """
    The gesture of Article 4 the signal matched.
    """

    signal: RefereeSignal
    """
    The arm signal it was estimated from.
    """

    confidence: float
    """
    The mean confidence of the signalling arm's keypoints over the signal, between 0 and
    1.
    """

    arm_crossed_the_chest: bool
    """
    Whether the signalling arm was across the chest just before the signal.
    """

    athlete_fell: bool
    """
    Whether an athlete went from standing to lying just before the signal.
    """

    athletes_stood_apart: bool
    """
    Whether both athletes stood apart through most of the signal.
    """

    hand_shape: HandShape | None
    """
    The shape the signalling hand was read in over the signal, ``None`` when it was
    never read.
    """


# %% estimation


@dataclass(kw_only=True)
class AnnouncementEstimator:
    """
    Estimates the referee's announcements from what the frames show: an arm above the
    head is ippon; at shoulder height, a pointing forefinger is a penalty, fingers up
    mate and a flat hand waza-ari; with the hand unread, the cues before and during the
    signal decide.
    """

    signal_detector: RefereeSignalDetector
    """
    Finds the referee's arm signals.
    """

    chest_crossing_window: datetime.timedelta = datetime.timedelta(seconds=1)
    """
    How long before a signal the arm is looked for across the chest.
    """

    fall_window: datetime.timedelta = datetime.timedelta(seconds=3)
    """
    How long before a signal an athlete's fall is looked for.
    """

    lying_aspect_ratio: float = 1.0
    """
    The least width over height of an athlete's box for the athlete to be lying.
    """

    least_score_duration: datetime.timedelta = datetime.timedelta(seconds=2.5)
    """
    The least time an arm is held at shoulder height for the signal to be a score,
    short of the three seconds of
    :attr:`RefereeingRule.GESTURES_ARE_HELD_THREE_TO_FIVE_SECONDS`.
    """

    hand_shape_classifier: HandShapeClassifier = field(
        default_factory=HandShapeClassifier
    )
    """
    Reads the shape of the signalling hand.
    """

    least_pointing_share: float = 0.25
    """
    The least share of the frames the hand is read in with the forefinger pointing for
    the signal to point, a forefinger reading as pointing only while turned to the
    camera.
    """

    least_facing_shoulder_width: float = 0.4
    """
    The least distance between the shoulders in the frame, in torso lengths, for the
    referee to face the camera, so that a wrist past their middle crosses the chest.
    """

    def estimate_announcements(
        self, *, observations: list[ContestObservation]
    ) -> list[DetectedAnnouncement]:
        """
        :param observations: The frames, in the order of their video times.
        :return: An announcement for each arm signal, in the order they start.
        """
        signals = self.signal_detector.detect_signals(
            poses=[
                RefereePose(
                    video_time=observation.video_time, pose=observation.referee_pose
                )
                for observation in observations
            ]
        )
        return [
            self._estimate_announcement(signal=signal, observations=observations)
            for signal in signals
        ]

    def _estimate_announcement(
        self, *, signal: RefereeSignal, observations: list[ContestObservation]
    ) -> DetectedAnnouncement:
        """
        :param signal: An arm signal.
        :param observations: The frames, in the order of their video times.
        :return: The announcement the signal shows.
        """
        before = [
            observation
            for observation in observations
            if signal.start - self.fall_window <= observation.video_time < signal.start
        ]
        arm_crossed_the_chest = any(
            self._arm_is_across_the_chest(pose=observation.referee_pose, arm=signal.arm)
            for observation in before
            if observation.video_time >= signal.start - self.chest_crossing_window
            and observation.referee_pose is not None
        )
        athlete_fell = self._athlete_fell(observations=before)
        during = [
            observation
            for observation in observations
            if signal.start <= observation.video_time <= signal.end
        ]
        athletes_stood_apart = self._athletes_stood_apart(observations=during)
        hand_shape = self._signal_hand_shape(observations=during, arm=signal.arm)
        return DetectedAnnouncement(
            gesture=self._gesture(
                posture=signal.posture,
                held_for_a_score=signal.end - signal.start >= self.least_score_duration,
                scored=arm_crossed_the_chest or athlete_fell,
                athletes_stood_apart=athletes_stood_apart,
                hand_shape=hand_shape,
            ),
            signal=signal,
            confidence=self._arm_confidence(signal=signal, observations=observations),
            arm_crossed_the_chest=arm_crossed_the_chest,
            athlete_fell=athlete_fell,
            athletes_stood_apart=athletes_stood_apart,
            hand_shape=hand_shape,
        )

    @staticmethod
    def _gesture(
        *,
        posture: ArmPosture,
        held_for_a_score: bool,
        scored: bool,
        athletes_stood_apart: bool,
        hand_shape: HandShape | None,
    ) -> RefereeingRule:
        """
        :param posture: How high the arm was held.
        :param held_for_a_score: Whether the arm was held for a score's duration.
        :param scored: Whether a chest crossing or a fall before the signal points to a
            score.
        :param athletes_stood_apart: Whether both athletes stood apart through it.
        :param hand_shape: The shape the signalling hand was most often held in.
        :return: The gesture the signal matches.
        """
        if posture == ArmPosture.RAISED_ABOVE_HEAD:
            return RefereeingRule.IPPON_GESTURE
        if hand_shape is not None:
            return {
                HandShape.POINTING_FOREFINGER: RefereeingRule.PENALTY_GESTURE,
                HandShape.FINGERS_UP: RefereeingRule.MATE_GESTURE,
                HandShape.FLAT: RefereeingRule.WAZA_ARI_GESTURE,
            }[hand_shape]
        if not held_for_a_score:
            return RefereeingRule.MATE_GESTURE
        if athletes_stood_apart:
            return RefereeingRule.PENALTY_GESTURE
        if scored:
            return RefereeingRule.WAZA_ARI_GESTURE
        return RefereeingRule.MATE_GESTURE

    def _arm_is_across_the_chest(self, *, pose: BodyPose, arm: ArmSide) -> bool:
        """
        :param pose: The referee's pose.
        :param arm: The arm looked at.
        :return: Whether the referee faces the camera and the arm's wrist is past the
            middle of the shoulders, on the side of the other shoulder.
        """
        shoulder = pose.keypoint(body_keypoint=arm.shoulder)
        wrist = pose.keypoint(body_keypoint=arm.wrist)
        left_shoulder_x = pose.keypoint(body_keypoint=BodyKeypoint.LEFT_SHOULDER).x
        right_shoulder_x = pose.keypoint(body_keypoint=BodyKeypoint.RIGHT_SHOULDER).x
        shoulder_width = abs(left_shoulder_x - right_shoulder_x)
        if shoulder_width < self.least_facing_shoulder_width * (
            ArmPostureClassifier.torso_length(pose=pose)
        ):
            return False
        middle = (left_shoulder_x + right_shoulder_x) / 2
        return (wrist.x - middle) * (shoulder.x - middle) < 0

    def _athlete_fell(self, *, observations: list[ContestObservation]) -> bool:
        """
        :param observations: The frames before a signal, in order.
        :return: Whether an athlete standing in one of them is lying in a later one.
        """
        for role in (PersonRole.ATHLETE_IN_BLUE, PersonRole.ATHLETE_IN_WHITE):
            athletes = [
                observation.people.person(role=role) for observation in observations
            ]
            lying = [
                self._is_lying(person=athlete)
                for athlete in athletes
                if athlete is not None
            ]
            if False in lying and True in lying[lying.index(False) :]:
                return True
        return False

    def _signal_hand_shape(
        self, *, observations: list[ContestObservation], arm: ArmSide
    ) -> HandShape | None:
        """
        :param observations: The frames of a signal.
        :param arm: The signalling arm.
        :return: The pointing forefinger when read in at least
            :attr:`least_pointing_share` of the frames the hand is read in, otherwise
            the shape read most often; ``None`` when the hand is never read.
        """
        shapes = Counter(
            shape
            for observation in observations
            if (hand := observation.hand(arm=arm)) is not None
            and (shape := self.hand_shape_classifier.classify(hand=hand)) is not None
        )
        if not shapes:
            return None
        pointing_share = shapes[HandShape.POINTING_FOREFINGER] / shapes.total()
        if pointing_share >= self.least_pointing_share:
            return HandShape.POINTING_FOREFINGER
        return shapes.most_common(1)[0][0]

    def _athletes_stood_apart(self, *, observations: list[ContestObservation]) -> bool:
        """
        :param observations: The frames of a signal.
        :return: Whether in most of them both athletes are in view, standing, and their
            boxes do not touch.
        """
        apart = [
            observation.people.athlete_in_blue is not None
            and observation.people.athlete_in_white is not None
            and not self._is_lying(person=observation.people.athlete_in_blue)
            and not self._is_lying(person=observation.people.athlete_in_white)
            and observation.people.athlete_in_blue.bounding_box.intersection_over_union(
                other=observation.people.athlete_in_white.bounding_box
            )
            == 0
            for observation in observations
        ]
        return sum(apart) > len(apart) / 2

    def _is_lying(self, *, person: DetectedPerson) -> bool:
        """
        :param person: An athlete.
        :return: Whether the athlete's box is at least as wide as :attr:`lying_aspect_ratio`
            times its height.
        """
        box = person.bounding_box
        return box.right - box.left >= self.lying_aspect_ratio * (box.bottom - box.top)

    @staticmethod
    def _arm_confidence(
        *, signal: RefereeSignal, observations: list[ContestObservation]
    ) -> float:
        """
        :param signal: An arm signal.
        :param observations: The frames, in order.
        :return: The mean confidence of the arm's shoulder, elbow and wrist over the
            frames of the signal.
        """
        confidences = [
            observation.referee_pose.keypoint(body_keypoint=body_keypoint).confidence
            for observation in observations
            if signal.start <= observation.video_time <= signal.end
            and observation.referee_pose is not None
            for body_keypoint in (
                signal.arm.shoulder,
                signal.arm.elbow,
                signal.arm.wrist,
            )
        ]
        return sum(confidences) / len(confidences)
