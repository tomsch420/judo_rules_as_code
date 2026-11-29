"""
What one frame of a contest video shows: the contest's people, their body keypoints and
the referee's hands.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from judo_rules_as_code.video.contest_people import ContestPeopleInFrame
from judo_rules_as_code.video.hand import HandPose
from judo_rules_as_code.video.pose import BodyPose
from judo_rules_as_code.video.referee_signal import ArmSide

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

    athlete_in_blue_pose: BodyPose | None = None
    """
    The keypoints of the athlete in blue, ``None`` when not located.
    """

    athlete_in_white_pose: BodyPose | None = None
    """
    The keypoints of the athlete in white, ``None`` when not located.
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
