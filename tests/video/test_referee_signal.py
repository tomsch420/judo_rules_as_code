"""
Tests of reading the referee's arm signals from poses the test builds.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose, Keypoint
from judo_rules_as_code.video.referee_signal import (
    ArmPosture,
    ArmPostureClassifier,
    ArmSide,
    RefereePose,
    RefereeSignal,
    RefereeSignalDetector,
)

# %% poses

# The referee stands with the shoulders at row 100 and the hips at row 200, a torso
# length of 100 pixels; the right arm hangs down.


def referee_pose(
    *, left_arm: ArmPosture, left_wrist_confidence: float = 0.9
) -> BodyPose:
    """
    :param left_arm: How the left arm is held.
    :param left_wrist_confidence: The confidence of the left wrist.
    :return: The pose of a standing referee holding the left arm so.
    """
    left_elbow, left_wrist = {
        ArmPosture.RAISED_ABOVE_HEAD: ((85, 40), (85, 10)),
        ArmPosture.RAISED_TO_SHOULDER_HEIGHT: ((60, 105), (30, 95)),
        ArmPosture.LOWERED: ((88, 150), (88, 190)),
    }[left_arm]
    positions = {
        BodyKeypoint.LEFT_SHOULDER: (90, 100),
        BodyKeypoint.RIGHT_SHOULDER: (110, 100),
        BodyKeypoint.LEFT_ELBOW: left_elbow,
        BodyKeypoint.LEFT_WRIST: left_wrist,
        BodyKeypoint.RIGHT_ELBOW: (112, 150),
        BodyKeypoint.RIGHT_WRIST: (112, 190),
        BodyKeypoint.LEFT_HIP: (92, 200),
        BodyKeypoint.RIGHT_HIP: (108, 200),
    }
    return BodyPose(
        keypoints=[
            Keypoint(
                body_keypoint=body_keypoint,
                x=positions.get(body_keypoint, (100, 50))[0],
                y=positions.get(body_keypoint, (100, 50))[1],
                confidence=(
                    left_wrist_confidence
                    if body_keypoint == BodyKeypoint.LEFT_WRIST
                    else 0.9
                ),
            )
            for body_keypoint in BodyKeypoint
        ]
    )


# %% posture


@pytest.mark.parametrize("posture", list(ArmPosture))
def test_the_posture_of_an_arm_is_read_from_its_height(posture: ArmPosture):
    """
    An arm is read as raised above the head, raised to shoulder height or lowered from
    where its elbow and wrist are against the shoulder.
    """
    pose = referee_pose(left_arm=posture)
    assert ArmPostureClassifier().classify(pose=pose, arm=ArmSide.LEFT) == posture


def test_an_upper_arm_at_shoulder_height_with_the_hand_raised_is_at_shoulder_height():
    """
    An arm whose elbow is at shoulder height and whose wrist is raised above the
    shoulder, short of the head, is raised to shoulder height.
    """
    pose = referee_pose(left_arm=ArmPosture.RAISED_TO_SHOULDER_HEIGHT)
    raised_hand = BodyPose(
        keypoints=[
            Keypoint(
                body_keypoint=keypoint.body_keypoint,
                x=keypoint.x,
                y=60,
                confidence=keypoint.confidence,
            )
            if keypoint.body_keypoint == BodyKeypoint.LEFT_WRIST
            else keypoint
            for keypoint in pose.keypoints
        ]
    )
    assert (
        ArmPostureClassifier().classify(pose=raised_hand, arm=ArmSide.LEFT)
        == ArmPosture.RAISED_TO_SHOULDER_HEIGHT
    )


def test_an_arm_with_an_uncertain_wrist_is_not_read():
    """
    An arm whose wrist is located below the least confidence has no posture.
    """
    pose = referee_pose(
        left_arm=ArmPosture.RAISED_ABOVE_HEAD, left_wrist_confidence=0.1
    )
    assert ArmPostureClassifier().classify(pose=pose, arm=ArmSide.LEFT) is None


# %% signals


def poses_holding(
    *, posture: ArmPosture, start_frame: int, frame_count: int, total_frames: int
) -> list[RefereePose]:
    """
    :param posture: The left arm's posture while held.
    :param start_frame: The frame the posture is first shown in.
    :param frame_count: The number of frames it is shown in.
    :param total_frames: The number of frames, at ten frames per second.
    :return: The referee's poses, the left arm lowered outside the frames it is held.
    """
    return [
        RefereePose(
            video_time=datetime.timedelta(milliseconds=100 * frame),
            pose=referee_pose(
                left_arm=(
                    posture
                    if start_frame <= frame < start_frame + frame_count
                    else ArmPosture.LOWERED
                )
            ),
        )
        for frame in range(total_frames)
    ]


def test_an_arm_held_raised_long_enough_is_a_signal():
    """
    An arm held raised from the first to the last frame for at least the least duration
    is one signal, from its first to its last frame.
    """
    detector = RefereeSignalDetector(classifier=ArmPostureClassifier())
    poses = poses_holding(
        posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
        start_frame=5,
        frame_count=8,
        total_frames=20,
    )
    assert detector.detect_signals(poses=poses) == [
        RefereeSignal(
            arm=ArmSide.LEFT,
            posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            start=datetime.timedelta(milliseconds=500),
            end=datetime.timedelta(milliseconds=1200),
        )
    ]


def test_an_arm_raised_only_briefly_is_no_signal():
    """
    An arm raised for less than the least duration is no signal.
    """
    detector = RefereeSignalDetector(classifier=ArmPostureClassifier())
    poses = poses_holding(
        posture=ArmPosture.RAISED_ABOVE_HEAD,
        start_frame=5,
        frame_count=3,
        total_frames=20,
    )
    assert detector.detect_signals(poses=poses) == []


def test_a_signal_continues_across_a_frame_without_the_referee():
    """
    A frame the referee is out of view in, shorter than the greatest gap, does not split
    a signal.
    """
    detector = RefereeSignalDetector(classifier=ArmPostureClassifier())
    poses = poses_holding(
        posture=ArmPosture.RAISED_ABOVE_HEAD,
        start_frame=0,
        frame_count=10,
        total_frames=10,
    )
    poses[4] = RefereePose(video_time=poses[4].video_time, pose=None)
    (signal,) = detector.detect_signals(poses=poses)
    assert (signal.start, signal.end) == (
        datetime.timedelta(),
        datetime.timedelta(milliseconds=900),
    )
