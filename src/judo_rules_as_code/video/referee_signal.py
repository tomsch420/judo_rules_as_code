"""
The referee's arm signals in a contest video: an arm held raised for a moment, read from
the referee's body keypoints.

Which announcement a signal makes is not read here; the gestures of the refereeing rules
are not yet members of the rulebook.
"""

from __future__ import annotations

import datetime
import math
from dataclasses import dataclass
from enum import StrEnum

from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose

# %% arms


class ArmSide(StrEnum):
    """
    One of the referee's arms, left and right being the referee's own.
    """

    LEFT = "left"
    """
    The left arm.
    """

    RIGHT = "right"
    """
    The right arm.
    """

    @property
    def shoulder(self) -> BodyKeypoint:
        """
        The shoulder of the arm.
        """
        return {
            ArmSide.LEFT: BodyKeypoint.LEFT_SHOULDER,
            ArmSide.RIGHT: BodyKeypoint.RIGHT_SHOULDER,
        }[self]

    @property
    def elbow(self) -> BodyKeypoint:
        """
        The elbow of the arm.
        """
        return {
            ArmSide.LEFT: BodyKeypoint.LEFT_ELBOW,
            ArmSide.RIGHT: BodyKeypoint.RIGHT_ELBOW,
        }[self]

    @property
    def wrist(self) -> BodyKeypoint:
        """
        The wrist of the arm.
        """
        return {
            ArmSide.LEFT: BodyKeypoint.LEFT_WRIST,
            ArmSide.RIGHT: BodyKeypoint.RIGHT_WRIST,
        }[self]


class ArmPosture(StrEnum):
    """
    How high an arm is held, as seen in the frame.
    """

    RAISED_ABOVE_HEAD = "raised above head"
    """
    The wrist well above the shoulder.
    """

    RAISED_TO_SHOULDER_HEIGHT = "raised to shoulder height"
    """
    The elbow about as high as the shoulder, and the wrist no lower than the shoulder
    and short of above the head.
    """

    LOWERED = "lowered"
    """
    Neither raised above the head nor to shoulder height.
    """


# %% posture of one frame


@dataclass(kw_only=True)
class ArmPostureClassifier:
    """
    Reads how high an arm is held from a pose, measuring heights in torso lengths, the
    distance from the middle of the shoulders to the middle of the hips.
    """

    least_keypoint_confidence: float = 0.3
    """
    The least confidence of each keypoint the reading needs.
    """

    above_head_margin: float = 0.6
    """
    How far above the shoulder the wrist is for the arm to be raised above the head.
    """

    shoulder_height_tolerance: float = 0.25
    """
    How far the elbow may be from the shoulder's height, and the wrist below it, for the
    arm to be raised to shoulder height.
    """

    def classify(self, *, pose: BodyPose, arm: ArmSide) -> ArmPosture | None:
        """
        :param pose: The referee's pose.
        :param arm: The arm to read.
        :return: How high the arm is held, ``None`` when a keypoint the reading needs is
            located below :attr:`least_keypoint_confidence`.
        """
        needed = [
            pose.keypoint(body_keypoint=body_keypoint)
            for body_keypoint in (
                arm.shoulder,
                arm.elbow,
                arm.wrist,
                BodyKeypoint.LEFT_SHOULDER,
                BodyKeypoint.RIGHT_SHOULDER,
                BodyKeypoint.LEFT_HIP,
                BodyKeypoint.RIGHT_HIP,
            )
        ]
        if (
            min(keypoint.confidence for keypoint in needed)
            < self.least_keypoint_confidence
        ):
            return None
        shoulder, elbow, wrist = needed[:3]
        torso_length = self.torso_length(pose=pose)
        if torso_length == 0:
            return None
        wrist_height = (shoulder.y - wrist.y) / torso_length
        elbow_height = (shoulder.y - elbow.y) / torso_length
        if wrist_height >= self.above_head_margin:
            return ArmPosture.RAISED_ABOVE_HEAD
        if (
            abs(elbow_height) <= self.shoulder_height_tolerance
            and wrist_height >= -self.shoulder_height_tolerance
        ):
            return ArmPosture.RAISED_TO_SHOULDER_HEIGHT
        return ArmPosture.LOWERED

    @staticmethod
    def torso_length(*, pose: BodyPose) -> float:
        """
        :param pose: A pose.
        :return: The distance in pixels from the middle of the shoulders to the middle
            of the hips.
        """
        left_shoulder, right_shoulder, left_hip, right_hip = (
            pose.keypoint(body_keypoint=body_keypoint)
            for body_keypoint in (
                BodyKeypoint.LEFT_SHOULDER,
                BodyKeypoint.RIGHT_SHOULDER,
                BodyKeypoint.LEFT_HIP,
                BodyKeypoint.RIGHT_HIP,
            )
        )
        return math.dist(
            (
                (left_shoulder.x + right_shoulder.x) / 2,
                (left_shoulder.y + right_shoulder.y) / 2,
            ),
            ((left_hip.x + right_hip.x) / 2, (left_hip.y + right_hip.y) / 2),
        )


# %% signals


@dataclass(frozen=True, kw_only=True)
class RefereePose:
    """
    The referee's pose at one moment of the video.
    """

    video_time: datetime.timedelta
    """
    The moment of the frame.
    """

    pose: BodyPose | None
    """
    The referee's keypoints, ``None`` while the referee is out of view.
    """


@dataclass(frozen=True, kw_only=True)
class RefereeSignal:
    """
    An arm the referee held raised for a while.
    """

    arm: ArmSide
    """
    The arm held raised.
    """

    posture: ArmPosture
    """
    How high it was held.
    """

    start: datetime.timedelta
    """
    The video time of the first frame showing it.
    """

    end: datetime.timedelta
    """
    The video time of the last frame showing it.
    """


@dataclass(kw_only=True)
class RefereeSignalDetector:
    """
    Finds the arm signals in the referee's poses over a stretch of video.
    """

    classifier: ArmPostureClassifier
    """
    Reads how high an arm is held in one pose.
    """

    least_duration: datetime.timedelta = datetime.timedelta(milliseconds=500)
    """
    The least time from the first to the last frame showing a posture for it to be a
    signal.
    """

    greatest_gap: datetime.timedelta = datetime.timedelta(milliseconds=500)
    """
    The longest time between two frames showing a posture for them to be one signal.
    """

    def detect_signals(self, *, poses: list[RefereePose]) -> list[RefereeSignal]:
        """
        :param poses: The referee's poses, in the order of their video times.
        :return: The signals of both arms, in the order they start.
        """
        signals = [
            signal
            for arm in ArmSide
            for signal in self._detect_arm_signals(poses=poses, arm=arm)
        ]
        return sorted(signals, key=lambda signal: signal.start)

    def _detect_arm_signals(
        self, *, poses: list[RefereePose], arm: ArmSide
    ) -> list[RefereeSignal]:
        """
        :param poses: The referee's poses, in the order of their video times.
        :param arm: The arm to follow.
        :return: The signals of that arm, each the frames showing one raised posture
            no more than :attr:`greatest_gap` apart, in the order they start.
        """
        postures = [
            (
                referee_pose.video_time,
                self.classifier.classify(pose=referee_pose.pose, arm=arm),
            )
            for referee_pose in poses
            if referee_pose.pose is not None
        ]
        signals = []
        for raised in (
            ArmPosture.RAISED_ABOVE_HEAD,
            ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
        ):
            times = [
                video_time for video_time, posture in postures if posture == raised
            ]
            runs: list[list[datetime.timedelta]] = []
            for video_time in times:
                if runs and video_time - runs[-1][-1] <= self.greatest_gap:
                    runs[-1].append(video_time)
                    continue
                runs.append([video_time])
            signals.extend(
                RefereeSignal(arm=arm, posture=raised, start=run[0], end=run[-1])
                for run in runs
                if run[-1] - run[0] >= self.least_duration
            )
        return sorted(signals, key=lambda signal: signal.start)
