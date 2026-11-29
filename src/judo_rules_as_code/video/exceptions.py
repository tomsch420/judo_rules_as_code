"""
The exceptions raised when a contest video cannot be read or a detection model does not
fit the people it is asked to find.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from krrood.exceptions import DataclassException

# %% recording


@dataclass(kw_only=True)
class RecordingUnreadable(DataclassException):
    """
    A contest recording whose file cannot be opened as a video.
    """

    path: Path
    """
    The file asked for.
    """

    def error_message(self) -> str:
        return f"{self.path} cannot be opened as a video."

    def suggest_correction(self) -> str:
        return "Check that the file exists and is a video opencv can decode."


# %% detection model


@dataclass(kw_only=True)
class UnknownPersonClass(DataclassException):
    """
    A class of a detection model that is none of the people of a contest.
    """

    class_name: str
    """
    The name the model gives the class.
    """

    def error_message(self) -> str:
        return f"The detection model's class {self.class_name!r} is not a person role."

    def suggest_correction(self) -> str:
        return (
            "Use a model whose classes are the referee and the athletes in blue and "
            "white, as the weights of Santos et al. are."
        )
