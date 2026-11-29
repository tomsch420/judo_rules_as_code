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


@dataclass(frozen=True, kw_only=True)
class VideoStretch:
    """
    A stretch of a video, from its first to its last frame.
    """

    start: datetime.timedelta
    """
    The video time of the first frame.
    """

    end: datetime.timedelta
    """
    The video time of the last frame.
    """

    @classmethod
    def split_into_stretches(
        cls, *, video_times: list[datetime.timedelta], greatest_gap: datetime.timedelta
    ) -> list[VideoStretch]:
        """
        :param video_times: Moments in increasing order.
        :param greatest_gap: The longest time between two moments of one stretch.
        :return: The stretches the moments fall into, in order.
        """
        stretches: list[VideoStretch] = []
        for video_time in video_times:
            if stretches and video_time - stretches[-1].end <= greatest_gap:
                stretches[-1] = cls(start=stretches[-1].start, end=video_time)
                continue
            stretches.append(cls(start=video_time, end=video_time))
        return stretches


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
