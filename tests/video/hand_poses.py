"""
Hands of the referee held in the shapes of the gestures, for tests.
"""

from __future__ import annotations

from judo_rules_as_code.video.hand import HandKeypoint, HandPose
from judo_rules_as_code.video.pose import LocatedPoint

# %% hands


def hand_pose(
    *,
    middle_tip: tuple[float, float],
    index_tip: tuple[float, float],
    confidence: float = 0.9,
) -> HandPose:
    """
    :param middle_tip: Where the middle fingertip is.
    :param index_tip: Where the forefinger's tip is.
    :param confidence: The confidence of every keypoint.
    :return: A hand with the wrist at (100, 200) and every other keypoint at the middle
        fingertip.
    """
    positions = {
        HandKeypoint.WRIST: (100, 200),
        HandKeypoint.INDEX_TIP: index_tip,
    }
    return HandPose(
        points=[
            LocatedPoint(
                x=positions.get(hand_keypoint, middle_tip)[0],
                y=positions.get(hand_keypoint, middle_tip)[1],
                confidence=confidence,
            )
            for hand_keypoint in HandKeypoint
        ]
    )


def fingers_up() -> HandPose:
    """
    :return: A hand with the fingers pointing straight up.
    """
    return hand_pose(middle_tip=(100, 100), index_tip=(90, 105))


def pointing_forefinger() -> HandPose:
    """
    :return: A closed fist with the forefinger extended sideways.
    """
    return hand_pose(middle_tip=(120, 190), index_tip=(180, 190))


def flat() -> HandPose:
    """
    :return: A hand with the fingers stretched sideways.
    """
    return hand_pose(middle_tip=(200, 200), index_tip=(195, 190))
