"""
Tests of reading the frames of a contest recording.
"""

from __future__ import annotations

import datetime
from pathlib import Path

import cv2
import numpy
import pytest

from judo_rules_as_code.video.exceptions import RecordingUnreadable
from judo_rules_as_code.video.recording import ContestRecording

# %% recording


@pytest.fixture
def grey_ramp_recording(tmp_path: Path) -> ContestRecording:
    """
    A video of ten frames at five frames per second, the frame at index ``i`` a plain
    grey of level ``20 * i``.
    """
    path = tmp_path / "grey_ramp.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 5, (64, 48))
    for index in range(10):
        writer.write(numpy.full((48, 64, 3), 20 * index, dtype=numpy.uint8))
    writer.release()
    return ContestRecording(path=path)


# %% frames


def test_frames_are_taken_at_each_multiple_of_the_interval(
    grey_ramp_recording: ContestRecording,
):
    """
    A frame is returned at the start and at each multiple of the interval after it.
    """
    frames = list(
        grey_ramp_recording.frames(interval=datetime.timedelta(milliseconds=400))
    )
    assert [frame.video_time for frame in frames] == [
        datetime.timedelta(milliseconds=milliseconds)
        for milliseconds in (0, 400, 800, 1200, 1600)
    ]


def test_each_frame_holds_the_picture_shown_at_its_time(
    grey_ramp_recording: ContestRecording,
):
    """
    Each frame returned is the picture the video shows at its video time.
    """
    frames = list(
        grey_ramp_recording.frames(interval=datetime.timedelta(milliseconds=400))
    )
    assert [round(frame.image.mean() / 20) * 20 for frame in frames] == [
        0,
        40,
        80,
        120,
        160,
    ]


def test_a_file_that_is_no_video_cannot_be_read(tmp_path: Path):
    """
    A path that is no video is refused when its first frame is asked for.
    """
    recording = ContestRecording(path=tmp_path / "missing.webm")
    with pytest.raises(RecordingUnreadable):
        next(recording.frames(interval=datetime.timedelta(seconds=1)))
