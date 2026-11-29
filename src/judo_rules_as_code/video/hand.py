"""
The referee's hands: their keypoints, located by a hand pose model in a crop around the
wrist, and the shape the hand is held in.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import IntEnum, StrEnum

from judo_rules_as_code.video.detection import BoundingBox
from judo_rules_as_code.video.pose import BodyPose, LocatedPoint, PoseEstimator
from judo_rules_as_code.video.recording import VideoFrame
from judo_rules_as_code.video.referee_signal import ArmSide

# %% keypoints


class HandKeypoint(IntEnum):
    """
    A point of the hand a hand pose model locates, valued as its position in the
    model's output, in the order of the COCO-WholeBody hand keypoints.
    """

    WRIST = 0
    """
    The wrist.
    """

    THUMB_BASE = 1
    """
    The base of the thumb.
    """

    THUMB_KNUCKLE = 2
    """
    The thumb's knuckle.
    """

    THUMB_JOINT = 3
    """
    The thumb's joint below the tip.
    """

    THUMB_TIP = 4
    """
    The tip of the thumb.
    """

    INDEX_KNUCKLE = 5
    """
    The forefinger's knuckle.
    """

    INDEX_MIDDLE_JOINT = 6
    """
    The forefinger's middle joint.
    """

    INDEX_END_JOINT = 7
    """
    The forefinger's joint below the tip.
    """

    INDEX_TIP = 8
    """
    The tip of the forefinger.
    """

    MIDDLE_KNUCKLE = 9
    """
    The middle finger's knuckle.
    """

    MIDDLE_MIDDLE_JOINT = 10
    """
    The middle finger's middle joint.
    """

    MIDDLE_END_JOINT = 11
    """
    The middle finger's joint below the tip.
    """

    MIDDLE_TIP = 12
    """
    The tip of the middle finger.
    """

    RING_KNUCKLE = 13
    """
    The ring finger's knuckle.
    """

    RING_MIDDLE_JOINT = 14
    """
    The ring finger's middle joint.
    """

    RING_END_JOINT = 15
    """
    The ring finger's joint below the tip.
    """

    RING_TIP = 16
    """
    The tip of the ring finger.
    """

    LITTLE_KNUCKLE = 17
    """
    The little finger's knuckle.
    """

    LITTLE_MIDDLE_JOINT = 18
    """
    The little finger's middle joint.
    """

    LITTLE_END_JOINT = 19
    """
    The little finger's joint below the tip.
    """

    LITTLE_TIP = 20
    """
    The tip of the little finger.
    """


@dataclass(frozen=True, kw_only=True)
class HandPose:
    """
    The keypoints of one hand in one frame.
    """

    points: list[LocatedPoint]
    """
    One located point for each :class:`HandKeypoint`, in their order.
    """

    def point(self, *, hand_keypoint: HandKeypoint) -> LocatedPoint:
        """
        :param hand_keypoint: The point of the hand asked for.
        :return: Where the model locates it.
        """
        return self.points[hand_keypoint]


# %% estimation


@dataclass(kw_only=True)
class HandEstimator:
    """
    Locates the keypoints of a hand in a square crop around the wrist, reaching along
    the forearm past it.
    """

    pose_estimator: PoseEstimator
    """
    The pose estimator running the hand model, with the model's square input size.
    """

    reach_past_the_wrist: float = 0.4
    """
    How far the crop's centre lies past the wrist, in forearm lengths.
    """

    side_in_forearm_lengths: float = 1.0
    """
    The side of the crop, before the estimator's padding, in forearm lengths.
    """

    least_forearm_length: float = 5.0
    """
    The least forearm length in pixels for a hand to be looked for.
    """

    def estimate_hand(
        self, *, frame: VideoFrame, pose: BodyPose, arm: ArmSide
    ) -> HandPose | None:
        """
        :param frame: The frame the person is in.
        :param pose: The person's body keypoints.
        :param arm: The arm whose hand is asked for.
        :return: The hand's keypoints, ``None`` when the forearm is shorter than
            :attr:`least_forearm_length`.
        """
        elbow = pose.keypoint(body_keypoint=arm.elbow)
        wrist = pose.keypoint(body_keypoint=arm.wrist)
        forearm_length = math.dist((elbow.x, elbow.y), (wrist.x, wrist.y))
        if forearm_length < self.least_forearm_length:
            return None
        centre_x = wrist.x + self.reach_past_the_wrist * (wrist.x - elbow.x)
        centre_y = wrist.y + self.reach_past_the_wrist * (wrist.y - elbow.y)
        half_side = self.side_in_forearm_lengths * forearm_length / 2
        return HandPose(
            points=self.pose_estimator.locate_points(
                frame=frame,
                bounding_box=BoundingBox(
                    left=centre_x - half_side,
                    top=centre_y - half_side,
                    right=centre_x + half_side,
                    bottom=centre_y + half_side,
                ),
            )
        )


# %% shape


class HandShape(StrEnum):
    """
    How a hand is held, as the gestures of Article 4 hold it.
    """

    FINGERS_UP = "fingers up"
    """
    The fingers pointing upwards, as in the mate gesture's flattened palm.
    """

    POINTING_FOREFINGER = "pointing forefinger"
    """
    The forefinger extended from a closed fist, as in the gesture of a penalty.
    """

    FLAT = "flat"
    """
    The fingers neither up nor closed, as in the score gestures' palm facing
    downwards.
    """


@dataclass(kw_only=True)
class HandShapeClassifier:
    """
    Reads the shape a hand is held in from its keypoints, measuring lengths in the
    distance from the wrist to the middle fingertip.
    """

    least_confidence: float = 0.25
    """
    The least mean confidence of the hand's keypoints for its shape to be read.
    """

    least_fingers_up: float = 0.7
    """
    How far above the wrist the middle fingertip is for the fingers to be up.
    """

    least_forefinger_reach: float = 1.5
    """
    How much farther from the wrist the forefinger's tip is than the middle
    fingertip for the forefinger to point.
    """

    def classify(self, *, hand: HandPose) -> HandShape | None:
        """
        :param hand: The hand's keypoints.
        :return: Its shape, ``None`` when it is located below :attr:`least_confidence`.
        """
        mean_confidence = sum(point.confidence for point in hand.points) / len(
            hand.points
        )
        if mean_confidence < self.least_confidence:
            return None
        wrist = hand.point(hand_keypoint=HandKeypoint.WRIST)
        middle_tip = hand.point(hand_keypoint=HandKeypoint.MIDDLE_TIP)
        index_tip = hand.point(hand_keypoint=HandKeypoint.INDEX_TIP)
        hand_length = math.dist((wrist.x, wrist.y), (middle_tip.x, middle_tip.y))
        if hand_length == 0:
            return None
        forefinger_reach = (
            math.dist((wrist.x, wrist.y), (index_tip.x, index_tip.y)) / hand_length
        )
        if forefinger_reach >= self.least_forefinger_reach:
            return HandShape.POINTING_FOREFINGER
        if (wrist.y - middle_tip.y) / hand_length >= self.least_fingers_up:
            return HandShape.FINGERS_UP
        return HandShape.FLAT
