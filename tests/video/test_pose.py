"""
Tests of estimating a detected person's body keypoints, from model distributions the
test fixes.
"""

from __future__ import annotations

import pytest

from judo_rules_as_code.video.detection import BoundingBox
from judo_rules_as_code.video.pose import BodyKeypoint, PoseEstimator
from judo_rules_as_code.video.recording import VideoFrame

from .fixed_pose_model import FixedPeakPoseModel

# %% box

# The box is 192 by 256 pixels around (496, 228); enlarged by the padding of 1.25 it
# spans 240 by 320 pixels, so one pixel of the 192 by 256 crop spans 1.25 frame pixels.


@pytest.fixture
def referee_box() -> BoundingBox:
    """
    A box of the crop's aspect ratio on the contest still.
    """
    return BoundingBox(left=400, top=100, right=592, bottom=356)


# %% keypoints


def test_a_keypoint_at_the_crop_centre_lies_at_the_box_centre(
    contest_still: VideoFrame, referee_box: BoundingBox
):
    """
    A keypoint the model places at the centre of its crop lies at the centre of the
    detected box.
    """
    estimator = PoseEstimator(
        model=FixedPeakPoseModel(
            column_bin=192, row_bin=256, column_score=0.75, row_score=0.5
        )
    )
    pose = estimator.estimate_pose(frame=contest_still, bounding_box=referee_box)
    nose = pose.keypoint(body_keypoint=BodyKeypoint.NOSE)
    assert (nose.x, nose.y) == (496, 228)


def test_a_keypoint_at_the_crop_corner_lies_at_the_padded_box_corner(
    contest_still: VideoFrame, referee_box: BoundingBox
):
    """
    A keypoint the model places at the top left corner of its crop lies at the top left
    corner of the box enlarged by the padding.
    """
    estimator = PoseEstimator(
        model=FixedPeakPoseModel(
            column_bin=0, row_bin=0, column_score=0.75, row_score=0.5
        )
    )
    pose = estimator.estimate_pose(frame=contest_still, bounding_box=referee_box)
    wrist = pose.keypoint(body_keypoint=BodyKeypoint.LEFT_WRIST)
    assert (wrist.x, wrist.y) == (376, 68)


def test_a_keypoint_is_as_confident_as_its_less_certain_coordinate(
    contest_still: VideoFrame, referee_box: BoundingBox
):
    """
    A keypoint's confidence is the lower of its column's and its row's score.
    """
    estimator = PoseEstimator(
        model=FixedPeakPoseModel(
            column_bin=192, row_bin=256, column_score=0.75, row_score=0.5
        )
    )
    pose = estimator.estimate_pose(frame=contest_still, bounding_box=referee_box)
    assert {keypoint.confidence for keypoint in pose.keypoints} == {0.5}


def test_the_model_sees_a_crop_of_its_input_size(
    contest_still: VideoFrame, referee_box: BoundingBox
):
    """
    The model is given one crop of its input's width and height, in three channels.
    """
    model = FixedPeakPoseModel(column_bin=0, row_bin=0, column_score=1, row_score=1)
    estimator = PoseEstimator(model=model)
    estimator.estimate_pose(frame=contest_still, bounding_box=referee_box)
    (model_input,) = model.inputs
    assert model_input.shape == (1, 3, estimator.input_height, estimator.input_width)
