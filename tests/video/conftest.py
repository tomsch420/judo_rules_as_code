"""
A still of a real contest, and a contest date the rule engine has rules for.
"""

from __future__ import annotations

import datetime
from pathlib import Path

import cv2
import pytest

from judo_rules_as_code.video.recording import VideoFrame

# %% contest still


@pytest.fixture
def contest_still() -> VideoFrame:
    """
    The frame at 3:25 of the 2017 Brazilian senior championship quarter-final between
    Emilia Lopes and Gabriela Chibana, at 1280 by 720 pixels, showing the referee, both
    athletes on the ground, and a referee and an athlete of the neighbouring mat.
    """
    path = (
        Path(__file__).parent
        / "frames"
        / "brasileiro-senior-2017-lopes-chibana-0325.jpg"
    )
    return VideoFrame(
        video_time=datetime.timedelta(minutes=3, seconds=25),
        image=cv2.imread(str(path)),
    )


# %% contest date


@pytest.fixture
def contest_date() -> datetime.date:
    """
    A day the refereeing rules of the version of 21 January 2026 apply on.
    """
    return datetime.date(2026, 2, 7)
