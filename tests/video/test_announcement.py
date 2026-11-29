"""
Tests of estimating the referee's announcements from frames the test builds, at ten
frames per second.
"""

from __future__ import annotations

import datetime

from judo_rules_as_code.rulebook.rule import RefereeingRule
from judo_rules_as_code.video.announcement import AnnouncementEstimator
from judo_rules_as_code.video.contest_people import ContestPeopleInFrame
from judo_rules_as_code.video.detection import (
    BoundingBox,
    DetectedPerson,
    PersonRole,
)
from judo_rules_as_code.video.hand import HandPose, HandShape
from judo_rules_as_code.video.observation import ContestObservation
from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose, Keypoint
from judo_rules_as_code.video.referee_signal import (
    ArmPosture,
    ArmPostureClassifier,
    RefereeSignalDetector,
)

from .hand_poses import fingers_up, flat, pointing_forefinger
from .referee_poses import referee_pose

# %% frames


def athlete(*, role: PersonRole, lying: bool, left: float = 300) -> DetectedPerson:
    """
    :param role: The athlete's role.
    :param lying: Whether the athlete lies on the mat.
    :param left: The left edge of the athlete's box.
    :return: The athlete, in a box wider than tall when lying and taller than wide when
        standing.
    """
    return DetectedPerson(
        role=role,
        bounding_box=(
            BoundingBox(left=left, top=500, right=left + 300, bottom=600)
            if lying
            else BoundingBox(left=left, top=300, right=left + 100, bottom=600)
        ),
        confidence=0.9,
    )


def observations(
    *,
    signal_posture: ArmPosture,
    white_lying: list[bool],
    crossed_frames: set[int] = frozenset(),
    signal_frames: range = range(30, 40),
    blue_left: float = 300,
    left_hand: HandPose | None = None,
) -> list[ContestObservation]:
    """
    :param signal_posture: The left arm's posture in the signal's frames.
    :param white_lying: Whether the athlete in white lies in each frame.
    :param crossed_frames: The frames before the signal with the left wrist across the
        chest.
    :param signal_frames: The frames the left arm is held in the signal's posture.
    :param blue_left: The left edge of the box of the athlete in blue.
    :param left_hand: The referee's left hand during the signal.
    :return: One observation per entry of ``white_lying``; the athlete in blue stands
        throughout.
    """
    referee = DetectedPerson(
        role=PersonRole.REFEREE,
        bounding_box=BoundingBox(left=0, top=0, right=200, bottom=300),
        confidence=0.9,
    )
    return [
        ContestObservation(
            people=ContestPeopleInFrame(
                video_time=datetime.timedelta(milliseconds=100 * frame),
                referee=referee,
                athlete_in_blue=athlete(
                    role=PersonRole.ATHLETE_IN_BLUE, lying=False, left=blue_left
                ),
                athlete_in_white=athlete(role=PersonRole.ATHLETE_IN_WHITE, lying=lying),
            ),
            referee_pose=referee_pose(
                left_arm=(
                    signal_posture if frame in signal_frames else ArmPosture.LOWERED
                ),
                left_wrist=(105, 130) if frame in crossed_frames else None,
            ),
            left_hand=left_hand if frame in signal_frames else None,
        )
        for frame, lying in enumerate(white_lying)
    ]


def estimator() -> AnnouncementEstimator:
    """
    :return: An estimator with the default thresholds.
    """
    return AnnouncementEstimator(
        signal_detector=RefereeSignalDetector(classifier=ArmPostureClassifier())
    )


# %% gestures


def test_an_arm_raised_above_the_head_is_the_ippon_gesture():
    """
    An arm held raised above the head shows ippon.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_ABOVE_HEAD, white_lying=[False] * 50
        )
    )
    assert announcement.gesture == RefereeingRule.IPPON_GESTURE


def test_an_arm_at_shoulder_height_after_nothing_is_the_mate_gesture():
    """
    An arm held at shoulder height with neither a chest crossing nor a fall before it
    shows mate.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 50,
        )
    )
    assert announcement.gesture == RefereeingRule.MATE_GESTURE


def test_an_arm_brought_across_the_chest_to_shoulder_height_is_the_waza_ari_gesture():
    """
    An arm at shoulder height that was across the chest just before shows waza-ari, as
    Article 4 has the waza-ari gesture start.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 70,
            crossed_frames={27, 28},
            signal_frames=range(30, 60),
        )
    )
    assert (announcement.gesture, announcement.arm_crossed_the_chest) == (
        RefereeingRule.WAZA_ARI_GESTURE,
        True,
    )


def test_an_arm_at_shoulder_height_after_a_fall_is_the_waza_ari_gesture():
    """
    An arm at shoulder height shortly after an athlete went from standing to lying shows
    waza-ari.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 15 + [True] * 55,
            signal_frames=range(30, 60),
        )
    )
    assert (announcement.gesture, announcement.athlete_fell) == (
        RefereeingRule.WAZA_ARI_GESTURE,
        True,
    )


def test_an_arm_at_shoulder_height_during_groundwork_is_the_mate_gesture():
    """
    An arm at shoulder height while an athlete has been lying throughout shows mate,
    since nobody fell.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[True] * 50,
        )
    )
    assert (announcement.gesture, announcement.athlete_fell) == (
        RefereeingRule.MATE_GESTURE,
        False,
    )


def test_the_confidence_is_that_of_the_signalling_arm():
    """
    An announcement is as confident as the signalling arm's keypoints were on average.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_ABOVE_HEAD, white_lying=[False] * 50
        )
    )
    expected = (
        observations(
            signal_posture=ArmPosture.RAISED_ABOVE_HEAD, white_lying=[False] * 50
        )[30]
        .referee_pose.keypoint(body_keypoint=announcement.signal.arm.wrist)
        .confidence
    )
    assert announcement.confidence == expected


def test_a_brief_arm_at_shoulder_height_after_a_fall_is_the_mate_gesture():
    """
    An arm held at shoulder height for less than the least score duration is mate even
    after a fall, as Article 4 has a score's gesture held for three to five seconds.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 15 + [True] * 35,
        )
    )
    assert (announcement.gesture, announcement.athlete_fell) == (
        RefereeingRule.MATE_GESTURE,
        True,
    )


def test_a_wrist_past_the_middle_of_a_side_on_referee_does_not_cross_the_chest():
    """
    A referee standing side-on, the shoulders close together in the frame, does not
    cross the chest by moving the wrist past their middle.
    """
    side_on = [
        ContestObservation(
            people=observation.people,
            referee_pose=BodyPose(
                keypoints=[
                    Keypoint(
                        body_keypoint=keypoint.body_keypoint,
                        x=100 + (keypoint.x - 100) / 10,
                        y=keypoint.y,
                        confidence=keypoint.confidence,
                    )
                    if keypoint.body_keypoint
                    in (BodyKeypoint.LEFT_SHOULDER, BodyKeypoint.RIGHT_SHOULDER)
                    else keypoint
                    for keypoint in observation.referee_pose.keypoints
                ]
            ),
        )
        for observation in observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 70,
            crossed_frames={27, 28},
            signal_frames=range(30, 60),
        )
    ]
    (announcement,) = estimator().estimate_announcements(observations=side_on)
    assert announcement.arm_crossed_the_chest is False


def test_a_long_arm_at_shoulder_height_while_the_athletes_stand_apart_is_a_penalty():
    """
    An arm held at shoulder height for a score's duration while both athletes stand
    apart shows a penalty, as Article 4 has a penalty follow Mate!

    and the return to the starting positions.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 70,
            crossed_frames={27, 28},
            signal_frames=range(30, 60),
            blue_left=800,
        )
    )
    assert (announcement.gesture, announcement.athletes_stood_apart) == (
        RefereeingRule.PENALTY_GESTURE,
        True,
    )


# %% hand shapes


def test_a_pointing_forefinger_at_shoulder_height_is_a_penalty_however_brief():
    """
    An arm at shoulder height with the forefinger pointing shows a penalty, as Article 4
    words the gesture of shido or hansoku-make, even when held briefly.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 50,
            left_hand=pointing_forefinger(),
        )
    )
    assert (announcement.gesture, announcement.hand_shape) == (
        RefereeingRule.PENALTY_GESTURE,
        HandShape.POINTING_FOREFINGER,
    )


def test_fingers_up_at_shoulder_height_are_mate_even_after_a_fall():
    """
    An arm at shoulder height with the fingers up shows mate, as Article 4 words its
    flattened palm, even held long after a fall.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 15 + [True] * 55,
            signal_frames=range(30, 60),
            left_hand=fingers_up(),
        )
    )
    assert announcement.gesture == RefereeingRule.MATE_GESTURE


def test_a_flat_hand_at_shoulder_height_is_waza_ari():
    """
    An arm at shoulder height with the hand flat shows waza-ari, as Article 4 words its
    palm facing downwards.
    """
    (announcement,) = estimator().estimate_announcements(
        observations=observations(
            signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
            white_lying=[False] * 50,
            left_hand=flat(),
        )
    )
    assert announcement.gesture == RefereeingRule.WAZA_ARI_GESTURE


def test_a_forefinger_pointing_in_a_quarter_of_the_frames_is_a_penalty():
    """
    A forefinger read pointing in at least the least pointing share of the frames shows
    a penalty, though the hand reads flat more often.
    """
    flat_signal = observations(
        signal_posture=ArmPosture.RAISED_TO_SHOULDER_HEIGHT,
        white_lying=[False] * 50,
        left_hand=flat(),
    )
    pointing_in_three_of_ten = [
        ContestObservation(
            people=observation.people,
            referee_pose=observation.referee_pose,
            left_hand=pointing_forefinger()
            if 30 <= frame < 33
            else observation.left_hand,
        )
        for frame, observation in enumerate(flat_signal)
    ]
    (announcement,) = estimator().estimate_announcements(
        observations=pointing_in_three_of_ten
    )
    assert (announcement.gesture, announcement.hand_shape) == (
        RefereeingRule.PENALTY_GESTURE,
        HandShape.POINTING_FOREFINGER,
    )
