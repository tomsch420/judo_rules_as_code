"""
Poses of the athletes on the ground, built from where their torsos lie, for tests.
"""

from __future__ import annotations

from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose, Keypoint

# %% poses


def athlete_pose(
    *,
    shoulders: tuple[float, float],
    hips: tuple[float, float],
    face_confidence: float = 0.9,
) -> BodyPose:
    """
    :param shoulders: Where the middle of the shoulders is.
    :param hips: Where the middle of the hips is.
    :param face_confidence: The confidence of the nose and the eyes.
    :return: A pose with both shoulders at the shoulders' middle, both hips at the
        hips' middle, and every other keypoint at the shoulders.
    """
    positions = {
        BodyKeypoint.LEFT_HIP: hips,
        BodyKeypoint.RIGHT_HIP: hips,
    }
    face = {BodyKeypoint.NOSE, BodyKeypoint.LEFT_EYE, BodyKeypoint.RIGHT_EYE}
    return BodyPose(
        keypoints=[
            Keypoint(
                body_keypoint=body_keypoint,
                x=positions.get(body_keypoint, shoulders)[0],
                y=positions.get(body_keypoint, shoulders)[1],
                confidence=face_confidence if body_keypoint in face else 0.9,
            )
            for body_keypoint in BodyKeypoint
        ]
    )


def lying_face_up() -> BodyPose:
    """
    :return: An athlete lying with the torso level and the face up.
    """
    return athlete_pose(shoulders=(300, 500), hips=(450, 505))


def lying_face_down() -> BodyPose:
    """
    :return: An athlete lying with the torso level and the face hidden.
    """
    return athlete_pose(shoulders=(300, 500), hips=(450, 505), face_confidence=0.1)


def on_and_over() -> BodyPose:
    """
    :return: An athlete bent over the lying one, the torso's middle above and near
        theirs.
    """
    return athlete_pose(shoulders=(360, 440), hips=(420, 470))


def standing_beside() -> BodyPose:
    """
    :return: An athlete standing upright beside the lying one.
    """
    return athlete_pose(shoulders=(380, 300), hips=(385, 450))
