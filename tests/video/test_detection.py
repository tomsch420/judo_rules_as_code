"""
Tests of finding the referee and the athletes in a frame, from a model output the test
fixes.
"""

from __future__ import annotations

import numpy
import pytest

from judo_rules_as_code.video.detection import (
    BoundingBox,
    PersonDetector,
    PersonRole,
)
from judo_rules_as_code.video.exceptions import UnknownPersonClass
from judo_rules_as_code.video.recording import VideoFrame

from .fixed_output_model import Candidate, FixedOutputModel, raw_output

# %% model output

# The still is 1280 by 720 pixels: it is halved into the 640 square and padded with 140
# rows above, so a box at input row y lies at frame row 2 * (y - 140).


@pytest.fixture
def model_output() -> numpy.ndarray:
    """
    An output with one athlete in white found twice, an athlete in blue, a referee, and
    a referee scored below the confidence threshold.
    """
    return raw_output(
        candidates=[
            Candidate(
                centre_x=330,
                centre_y=380,
                width=140,
                height=120,
                role=PersonRole.ATHLETE_IN_WHITE,
                score=0.875,
            ),
            Candidate(
                centre_x=335,
                centre_y=382,
                width=140,
                height=120,
                role=PersonRole.ATHLETE_IN_WHITE,
                score=0.625,
            ),
            Candidate(
                centre_x=250,
                centre_y=380,
                width=200,
                height=60,
                role=PersonRole.ATHLETE_IN_BLUE,
                score=0.75,
            ),
            Candidate(
                centre_x=225,
                centre_y=270,
                width=100,
                height=240,
                role=PersonRole.REFEREE,
                score=0.5,
            ),
            Candidate(
                centre_x=500,
                centre_y=250,
                width=40,
                height=120,
                role=PersonRole.REFEREE,
                score=0.125,
            ),
        ]
    )


# %% detection


def test_each_person_is_found_once_above_the_confidence_threshold(
    contest_still: VideoFrame, model_output: numpy.ndarray
):
    """
    Of two overlapping boxes of one role only the higher scored is kept, and a box
    scored below the threshold is dropped.
    """
    detector = PersonDetector(model=FixedOutputModel(output=model_output))
    people = detector.detect_people(frame=contest_still)
    assert [(person.role, person.confidence) for person in people] == [
        (PersonRole.ATHLETE_IN_WHITE, 0.875),
        (PersonRole.ATHLETE_IN_BLUE, 0.75),
        (PersonRole.REFEREE, 0.5),
    ]


def test_boxes_are_given_in_the_pixels_of_the_frame(
    contest_still: VideoFrame, model_output: numpy.ndarray
):
    """
    A box the model gives in its square input is returned in the pixels of the frame.
    """
    detector = PersonDetector(model=FixedOutputModel(output=model_output))
    people = detector.detect_people(frame=contest_still)
    assert [person.bounding_box for person in people] == [
        BoundingBox(left=520, top=360, right=800, bottom=600),
        BoundingBox(left=300, top=420, right=700, bottom=540),
        BoundingBox(left=350, top=20, right=550, bottom=500),
    ]


def test_the_model_sees_the_frame_letterboxed_into_its_square_input(
    contest_still: VideoFrame, model_output: numpy.ndarray
):
    """
    The model is given the frame scaled into its square input, padded in grey above and
    below.
    """
    model = FixedOutputModel(output=model_output)
    detector = PersonDetector(model=model)
    detector.detect_people(frame=contest_still)
    (model_input,) = model.inputs
    assert model_input.shape == (1, 3, detector.input_size, detector.input_size)
    assert numpy.all(model_input[0, :, :140, :] == numpy.float32(114 / 255))


def test_a_model_class_that_is_no_person_role_is_refused(
    contest_still: VideoFrame, model_output: numpy.ndarray
):
    """
    A model with a class that is none of the person roles is refused.
    """
    model = FixedOutputModel(
        output=model_output, names=["referee", "athlete_blue", "spectator"]
    )
    with pytest.raises(UnknownPersonClass):
        PersonDetector(model=model).detect_people(frame=contest_still)
