"""
Tests running the real ONNX export of the weights of Santos et al. on a contest still;
skipped where the export is not at hand, as in the continuous integration.
"""

from __future__ import annotations

import os
from enum import StrEnum
from pathlib import Path

import onnxruntime
import pytest

from judo_rules_as_code.video.detection import PersonDetector, PersonRole
from judo_rules_as_code.video.contest_people import ContestPeopleTracker
from judo_rules_as_code.video.onnx_model import OnnxDetectionModel, OnnxPoseModel
from judo_rules_as_code.video.pose import PoseEstimator
from judo_rules_as_code.video.referee_signal import (
    ArmPosture,
    ArmPostureClassifier,
    ArmSide,
)
from judo_rules_as_code.video.recording import VideoFrame

# %% model


class RealModelEnvironmentVariable(StrEnum):
    """
    The environment variables the tests of the real model read.
    """

    PERSON_DETECTION_MODEL = "JUDO_PERSON_DETECTION_MODEL"
    """
    The path of the ONNX export of the weights of Santos et al.
    """

    POSE_MODEL = "JUDO_POSE_MODEL"
    """
    The path of the ONNX export of RTMPose's body model.
    """


@pytest.fixture
def onnx_model() -> OnnxDetectionModel:
    """
    The model the environment names, or a skip without one.
    """
    path = os.environ.get(RealModelEnvironmentVariable.PERSON_DETECTION_MODEL)
    if path is None:
        pytest.skip(
            f"{RealModelEnvironmentVariable.PERSON_DETECTION_MODEL} names no model."
        )
    return OnnxDetectionModel(path=Path(path))


@pytest.fixture
def onnx_pose_model() -> OnnxPoseModel:
    """
    The pose model the environment names, or a skip without one.
    """
    path = os.environ.get(RealModelEnvironmentVariable.POSE_MODEL)
    if path is None:
        pytest.skip(f"{RealModelEnvironmentVariable.POSE_MODEL} names no model.")
    return OnnxPoseModel(path=Path(path))


# %% real model


def test_the_export_classes_are_the_person_roles(onnx_model: OnnxDetectionModel):
    """
    The export's classes are the referee and the athletes in blue and white, in the
    order the roles are declared.
    """
    assert onnx_model.roles() == list(PersonRole)


def test_the_model_runs_on_the_first_preferred_provider_available(
    onnx_model: OnnxDetectionModel,
):
    """
    The model runs on the first of its preferred execution providers this machine
    offers, the graphics card where onnxruntime reaches one.
    """
    available = onnxruntime.get_available_providers()
    first_available = next(
        provider for provider in onnx_model.execution_providers if provider in available
    )
    assert onnx_model.session.get_providers()[0] == first_available


def test_the_referee_and_both_athletes_are_found_in_a_contest_still(
    onnx_model: OnnxDetectionModel, contest_still: VideoFrame
):
    """
    The real model finds a referee, an athlete in blue and an athlete in white in a
    still of a real contest.
    """
    people = PersonDetector(model=onnx_model).detect_people(frame=contest_still)
    assert {person.role for person in people} == set(PersonRole)


def test_the_walking_referee_holds_both_arms_lowered(
    onnx_model: OnnxDetectionModel,
    onnx_pose_model: OnnxPoseModel,
    contest_still: VideoFrame,
):
    """
    The contest's referee, walking past the athletes with both arms down in the still,
    is read with both arms lowered.
    """
    people = ContestPeopleTracker().follow(
        video_time=contest_still.video_time,
        people=PersonDetector(model=onnx_model).detect_people(frame=contest_still),
    )
    pose = PoseEstimator(model=onnx_pose_model).estimate_pose(
        frame=contest_still, bounding_box=people.referee.bounding_box
    )
    classifier = ArmPostureClassifier()
    assert [classifier.classify(pose=pose, arm=arm) for arm in ArmSide] == [
        ArmPosture.LOWERED,
        ArmPosture.LOWERED,
    ]
