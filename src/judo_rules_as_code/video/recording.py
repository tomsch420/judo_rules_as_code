"""
A contest recording on disk and the frames read from it.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy
from typing_extensions import Iterator

from judo_rules_as_code.video.exceptions import RecordingUnreadable

# %% frames


@dataclass(frozen=True, kw_only=True)
class VideoFrame:
    """
    One picture of a recording, at the moment it shows.
    """

    video_time: datetime.timedelta
    """
    The moment of the frame, counted from the start of the video.
    """

    image: numpy.ndarray
    """
    The picture as rows of pixels, each in blue, green and red, as opencv decodes it.
    """


# %% recording


@dataclass(frozen=True, kw_only=True)
class ContestRecording:
    """
    A video file showing a contest.
    """

    path: Path
    """
    The video file.
    """

    def frames(self, *, interval: datetime.timedelta) -> Iterator[VideoFrame]:
        """
        :param interval: The video time between two frames returned.
        :return: The frames from the start of the video, the first at or after each
            multiple of the interval.
        """
        capture = cv2.VideoCapture(str(self.path))
        if not capture.isOpened():
            raise RecordingUnreadable(path=self.path)
        next_video_time = datetime.timedelta()
        while capture.grab():
            video_time = datetime.timedelta(
                milliseconds=capture.get(cv2.CAP_PROP_POS_MSEC)
            )
            if video_time < next_video_time:
                continue
            _, image = capture.retrieve()
            yield VideoFrame(video_time=video_time, image=image)
            next_video_time += interval
        capture.release()
