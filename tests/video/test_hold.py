"""
Tests of the holds the system announces itself from the athletes' poses.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.event import TechnicalScore
from judo_rules_as_code.video.contest_people import ContestPeopleInFrame
from judo_rules_as_code.video.detection import (
    BoundingBox,
    DetectedPerson,
    PersonRole,
)
from judo_rules_as_code.video.hold import (
    DetectedHold,
    HoldClassifier,
    HoldDetector,
)
from judo_rules_as_code.video.observation import ContestObservation
from judo_rules_as_code.video.pose import BodyPose
from judo_rules_as_code.video.recording import VideoStretch

from .athlete_poses import (
    lying_face_down,
    lying_face_up,
    on_and_over,
    standing_beside,
)

# %% frames


def athlete_around(*, pose: BodyPose | None, role: PersonRole) -> DetectedPerson | None:
    """
    :param pose: An athlete's pose.
    :param role: The athlete's role.
    :return: The athlete detected in the box around the pose's keypoints.
    """
    if pose is None:
        return None
    return DetectedPerson(
        role=role,
        bounding_box=BoundingBox(
            left=min(keypoint.x for keypoint in pose.keypoints),
            top=min(keypoint.y for keypoint in pose.keypoints),
            right=max(keypoint.x for keypoint in pose.keypoints),
            bottom=max(keypoint.y for keypoint in pose.keypoints),
        ),
        confidence=0.9,
    )


def observation(
    *,
    frame: int,
    blue: BodyPose | None,
    white: BodyPose | None,
    blue_box_pose: BodyPose | None = None,
) -> ContestObservation:
    """
    :param frame: The frame's index, at ten frames per second.
    :param blue: The pose of the athlete in blue.
    :param white: The pose of the athlete in white.
    :param blue_box_pose: The pose the box of the athlete in blue is drawn around, if
        another than their pose.
    :return: The frame, each athlete detected in the box around a pose.
    """
    return ContestObservation(
        people=ContestPeopleInFrame(
            video_time=datetime.timedelta(milliseconds=100 * frame),
            referee=None,
            athlete_in_blue=athlete_around(
                pose=blue_box_pose or blue, role=PersonRole.ATHLETE_IN_BLUE
            ),
            athlete_in_white=athlete_around(
                pose=white, role=PersonRole.ATHLETE_IN_WHITE
            ),
        ),
        referee_pose=None,
        athlete_in_blue_pose=blue,
        athlete_in_white_pose=white,
    )


# %% one frame


def test_an_athlete_on_and_over_one_lying_face_up_holds():
    """
    The athlete on and over an athlete lying face up holds them down.
    """
    frame = observation(frame=0, blue=on_and_over(), white=lying_face_up())
    assert HoldClassifier().holding_athlete(observation=frame) == (
        PersonRole.ATHLETE_IN_BLUE
    )


def test_an_athlete_lying_face_down_is_not_held():
    """
    An athlete lying face down, the back not on the tatami, is not held down.
    """
    frame = observation(frame=0, blue=on_and_over(), white=lying_face_down())
    assert HoldClassifier().holding_athlete(observation=frame) is None


def test_an_athlete_whose_box_lies_below_does_not_hold():
    """
    An athlete whose keypoints read on and over, but whose box lies below the other
    athlete's, does not hold: the keypoints are the other athlete's.
    """
    frame = observation(
        frame=0,
        blue=on_and_over(),
        white=lying_face_up(),
        blue_box_pose=lying_face_up(),
    )
    frame = ContestObservation(
        people=ContestPeopleInFrame(
            video_time=frame.video_time,
            referee=None,
            athlete_in_blue=frame.people.athlete_in_blue,
            athlete_in_white=athlete_around(
                pose=on_and_over(), role=PersonRole.ATHLETE_IN_WHITE
            ),
        ),
        referee_pose=None,
        athlete_in_blue_pose=frame.athlete_in_blue_pose,
        athlete_in_white_pose=frame.athlete_in_white_pose,
    )
    assert HoldClassifier().holding_athlete(observation=frame) is None


def test_an_athlete_standing_beside_does_not_hold():
    """
    An athlete standing upright beside one lying face up does not hold them down.
    """
    frame = observation(frame=0, blue=standing_beside(), white=lying_face_up())
    assert HoldClassifier().holding_athlete(observation=frame) is None


# %% holds


def test_frames_of_one_athlete_holding_make_one_hold_across_a_short_gap():
    """
    Frames of the same athlete holding, with a gap shorter than the greatest gap, make
    one hold from the first to the last of them.
    """
    frames = [
        observation(frame=frame, blue=on_and_over(), white=lying_face_up())
        if frame not in (7, 8)
        else observation(frame=frame, blue=standing_beside(), white=lying_face_up())
        for frame in range(20)
    ]
    detector = HoldDetector(classifier=HoldClassifier())
    assert detector.detect_holds(observations=frames) == [
        DetectedHold(
            holding_athlete=PersonRole.ATHLETE_IN_BLUE,
            start=datetime.timedelta(),
            end=datetime.timedelta(milliseconds=1900),
        )
    ]


def test_a_hold_shorter_than_the_least_duration_is_no_hold():
    """
    Frames of holding spanning less than the least duration make no hold.
    """
    frames = [
        observation(frame=frame, blue=on_and_over(), white=lying_face_up())
        for frame in range(5)
    ]
    assert (
        HoldDetector(classifier=HoldClassifier()).detect_holds(observations=frames)
        == []
    )


@pytest.mark.parametrize(
    "technical_score", [TechnicalScore.WAZA_ARI, TechnicalScore.YUKO]
)
def test_a_hold_earns_the_score_of_its_time(
    technical_score: TechnicalScore, contest_date: datetime.date
):
    """
    A hold lasting a score's least osaekomi time earns that score.
    """
    least_time = technical_score.least_osaekomi_time.value.value_on(
        day=contest_date
    ).value
    hold = DetectedHold(
        holding_athlete=PersonRole.ATHLETE_IN_WHITE,
        start=datetime.timedelta(seconds=30),
        end=datetime.timedelta(seconds=30) + least_time,
    )
    assert hold.earned_score(day=contest_date) == technical_score


# %% stretches


def test_moments_closer_than_the_gap_fall_into_one_stretch():
    """
    Moments no farther apart than the greatest gap fall into one stretch, a longer gap
    starting the next.
    """
    seconds = [0.0, 0.4, 0.8, 2.0, 2.3]
    stretches = VideoStretch.split_into_stretches(
        video_times=[datetime.timedelta(seconds=second) for second in seconds],
        greatest_gap=datetime.timedelta(milliseconds=500),
    )
    assert stretches == [
        VideoStretch(
            start=datetime.timedelta(), end=datetime.timedelta(milliseconds=800)
        ),
        VideoStretch(
            start=datetime.timedelta(seconds=2),
            end=datetime.timedelta(milliseconds=2300),
        ),
    ]
