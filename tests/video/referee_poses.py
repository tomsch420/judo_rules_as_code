"""
Poses of a standing referee holding the left arm as a test chooses.
"""

from __future__ import annotations

from judo_rules_as_code.video.pose import BodyKeypoint, BodyPose, Keypoint
from judo_rules_as_code.video.referee_signal import ArmPosture

# %% poses

# The referee stands with the shoulders at row 100 and the hips at row 200, a torso
# length of 100 pixels; the right arm hangs down.


def referee_pose(
    *,
    left_arm: ArmPosture,
    left_wrist_confidence: float = 0.9,
    left_wrist: tuple[float, float] | None = None,
) -> BodyPose:
    """
    :param left_arm: How the left arm is held.
    :param left_wrist_confidence: The confidence of the left wrist.
    :param left_wrist: Where the left wrist is instead, if elsewhere than the posture
        puts it.
    :return: The pose of a standing referee holding the left arm so.
    """
    left_elbow, posture_wrist = {
        ArmPosture.RAISED_ABOVE_HEAD: ((85, 40), (85, 10)),
        ArmPosture.RAISED_TO_SHOULDER_HEIGHT: ((60, 105), (30, 95)),
        ArmPosture.LOWERED: ((88, 150), (88, 190)),
    }[left_arm]
    positions = {
        BodyKeypoint.LEFT_SHOULDER: (70, 100),
        BodyKeypoint.RIGHT_SHOULDER: (130, 100),
        BodyKeypoint.LEFT_ELBOW: left_elbow,
        BodyKeypoint.LEFT_WRIST: left_wrist or posture_wrist,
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
