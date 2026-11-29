"""
Tests of following the contest's referee and athletes through the frames.
"""

from __future__ import annotations

import datetime

from judo_rules_as_code.video.contest_people import ContestPeopleTracker
from judo_rules_as_code.video.detection import (
    BoundingBox,
    DetectedPerson,
    PersonRole,
)

# %% people


def person(
    *, role: PersonRole, left: float, top: float, right: float, bottom: float
) -> DetectedPerson:
    """
    :param role: The person's role.
    :param left: The left edge of the person's box.
    :param top: The top edge of the person's box.
    :param right: The right edge of the person's box.
    :param bottom: The bottom edge of the person's box.
    :return: The person, found at full confidence.
    """
    return DetectedPerson(
        role=role,
        bounding_box=BoundingBox(left=left, top=top, right=right, bottom=bottom),
        confidence=1.0,
    )


# %% picking


def test_without_a_frame_before_the_largest_of_each_role_is_taken():
    """
    In the first frame the largest person of each role is the contest's, as the camera
    follows the contest.
    """
    near_referee = person(
        role=PersonRole.REFEREE, left=100, top=100, right=200, bottom=400
    )
    far_referee = person(
        role=PersonRole.REFEREE, left=900, top=150, right=940, bottom=250
    )
    people = ContestPeopleTracker().follow(
        video_time=datetime.timedelta(), people=[far_referee, near_referee]
    )
    assert people.referee == near_referee


def test_the_person_overlapping_the_one_before_is_kept_over_a_larger_one():
    """
    A person overlapping the one kept in the frame before is kept, even when a larger
    person of the same role comes into view.
    """
    athlete = person(
        role=PersonRole.ATHLETE_IN_WHITE, left=400, top=300, right=500, bottom=500
    )
    moved = person(
        role=PersonRole.ATHLETE_IN_WHITE, left=410, top=300, right=510, bottom=500
    )
    coach = person(
        role=PersonRole.ATHLETE_IN_WHITE, left=0, top=200, right=300, bottom=720
    )
    tracker = ContestPeopleTracker()
    tracker.follow(video_time=datetime.timedelta(), people=[athlete])
    people = tracker.follow(
        video_time=datetime.timedelta(milliseconds=33), people=[coach, moved]
    )
    assert people.athlete_in_white == moved


def test_a_brief_absence_does_not_switch_to_another_person():
    """
    While the person kept goes undetected for less than the longest absence, no other
    person of the role is taken, and the person is kept again on returning.
    """
    referee = person(role=PersonRole.REFEREE, left=600, top=60, right=900, bottom=760)
    neighbouring_referee = person(
        role=PersonRole.REFEREE, left=1830, top=250, right=1920, bottom=600
    )
    tracker = ContestPeopleTracker()
    tracker.follow(
        video_time=datetime.timedelta(), people=[referee, neighbouring_referee]
    )
    during = tracker.follow(
        video_time=datetime.timedelta(milliseconds=100),
        people=[neighbouring_referee],
    )
    after = tracker.follow(
        video_time=datetime.timedelta(milliseconds=200),
        people=[referee, neighbouring_referee],
    )
    assert (during.referee, after.referee) == (None, referee)


def test_after_a_long_absence_the_largest_is_taken_again():
    """
    Once the person kept has gone undetected for longer than the longest absence, the
    largest person of the role is taken.
    """
    referee = person(role=PersonRole.REFEREE, left=600, top=60, right=900, bottom=760)
    neighbouring_referee = person(
        role=PersonRole.REFEREE, left=1830, top=250, right=1920, bottom=600
    )
    tracker = ContestPeopleTracker()
    tracker.follow(video_time=datetime.timedelta(), people=[referee])
    people = tracker.follow(
        video_time=tracker.longest_absence + datetime.timedelta(milliseconds=1),
        people=[neighbouring_referee],
    )
    assert people.referee == neighbouring_referee


def test_a_role_nobody_in_view_has_is_left_empty():
    """
    A role no person in the frame has is ``None`` for that frame.
    """
    athlete = person(
        role=PersonRole.ATHLETE_IN_BLUE, left=0, top=0, right=10, bottom=10
    )
    people = ContestPeopleTracker().follow(
        video_time=datetime.timedelta(), people=[athlete]
    )
    assert (people.referee, people.athlete_in_white) == (None, None)


# %% box measures


def test_boxes_apart_share_nothing():
    """
    Two boxes that do not touch have an intersection over union of 0.
    """
    first = BoundingBox(left=0, top=0, right=10, bottom=10)
    second = BoundingBox(left=20, top=0, right=30, bottom=10)
    assert first.intersection_over_union(other=second) == 0


def test_boxes_overlapping_by_half_their_width_share_a_third():
    """
    Two equal boxes shifted by half their width share one third of the area they cover.
    """
    first = BoundingBox(left=0, top=0, right=10, bottom=10)
    second = BoundingBox(left=5, top=0, right=15, bottom=10)
    assert first.intersection_over_union(other=second) == 50 / 150
