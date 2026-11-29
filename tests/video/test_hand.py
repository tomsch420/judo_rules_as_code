"""
Tests of locating the referee's hand and reading the shape it is held in.
"""

from __future__ import annotations

import pytest

from judo_rules_as_code.video.hand import (
    HandEstimator,
    HandKeypoint,
    HandPose,
    HandShape,
    HandShapeClassifier,
)
from judo_rules_as_code.video.pose import PoseEstimator
from judo_rules_as_code.video.recording import VideoFrame
from judo_rules_as_code.video.referee_signal import ArmPosture, ArmSide

from .fixed_pose_model import FixedPeakPoseModel
from .hand_poses import fingers_up, flat, hand_pose, pointing_forefinger
from .referee_poses import referee_pose

# %% shapes


@pytest.mark.parametrize(
    "hand, shape",
    [
        (fingers_up(), HandShape.FINGERS_UP),
        (pointing_forefinger(), HandShape.POINTING_FOREFINGER),
        (flat(), HandShape.FLAT),
    ],
)
def test_the_shape_of_a_hand_is_read_from_its_fingertips(
    hand: HandPose, shape: HandShape
):
    """
    A hand is read as held with the fingers up, pointing the forefinger or flat from
    where its middle fingertip and forefinger's tip are against the wrist.
    """
    assert HandShapeClassifier().classify(hand=hand) == shape


def test_an_uncertain_hand_is_not_read():
    """
    A hand whose keypoints are located below the least confidence has no shape.
    """
    hand = hand_pose(middle_tip=(100, 100), index_tip=(90, 105), confidence=0.1)
    assert HandShapeClassifier().classify(hand=hand) is None


# %% crop

# The left forearm of the lowered arm runs from the elbow at (88, 150) to the wrist at
# (88, 190); the crop is centred 0.4 forearm lengths past the wrist, at (88, 206).


def hand_estimator(*, model: FixedPeakPoseModel) -> HandEstimator:
    """
    :param model: The hand model to run.
    :return: An estimator running it on square crops of 256 pixels.
    """
    return HandEstimator(
        pose_estimator=PoseEstimator(model=model, input_width=256, input_height=256)
    )


def test_the_hand_is_looked_for_past_the_wrist_along_the_forearm(
    contest_still: VideoFrame,
):
    """
    A keypoint the hand model places at the centre of its crop lies past the wrist,
    along the forearm.
    """
    model = FixedPeakPoseModel(
        column_bin=256,
        row_bin=256,
        column_score=1,
        row_score=1,
        column_bin_count=512,
        row_bin_count=512,
        keypoint_count=len(HandKeypoint),
    )
    hand = hand_estimator(model=model).estimate_hand(
        frame=contest_still,
        pose=referee_pose(left_arm=ArmPosture.LOWERED),
        arm=ArmSide.LEFT,
    )
    wrist = hand.point(hand_keypoint=HandKeypoint.WRIST)
    assert (wrist.x, wrist.y) == (88, 206)


def test_a_hand_at_the_end_of_a_too_short_forearm_is_not_looked_for(
    contest_still: VideoFrame,
):
    """
    No hand is looked for when the forearm is shorter than the least forearm length.
    """
    model = FixedPeakPoseModel(column_bin=0, row_bin=0, column_score=1, row_score=1)
    pose = referee_pose(left_arm=ArmPosture.LOWERED, left_wrist=(88, 152))
    assert (
        hand_estimator(model=model).estimate_hand(
            frame=contest_still, pose=pose, arm=ArmSide.LEFT
        )
        is None
    )
