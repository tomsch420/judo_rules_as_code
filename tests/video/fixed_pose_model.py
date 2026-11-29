"""
A pose model whose distributions a test fixes, peaked at the crop pixel the test chooses
for each keypoint.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy

from judo_rules_as_code.video.pose import (
    BodyKeypoint,
    CoordinateDistributions,
    PoseModel,
)

# %% model


@dataclass(kw_only=True)
class FixedPeakPoseModel(PoseModel):
    """
    A pose model that scores, for every keypoint, one column bin and one row bin and no
    other, and keeps the inputs it was asked about.
    """

    column_bin: int
    """
    The column bin scored for every keypoint.
    """

    row_bin: int
    """
    The row bin scored for every keypoint.
    """

    column_score: float
    """
    The score of the column bin.
    """

    row_score: float
    """
    The score of the row bin.
    """

    column_bin_count: int = 384
    """
    The number of column bins, twice the crop's width of 192.
    """

    row_bin_count: int = 512
    """
    The number of row bins, twice the crop's height of 256.
    """

    keypoint_count: int = len(BodyKeypoint)
    """
    The number of keypoints, the body model's 17 unless given.
    """

    inputs: list[numpy.ndarray] = field(default_factory=list)
    """
    The model inputs received, in order.
    """

    def infer(self, *, model_input: numpy.ndarray) -> CoordinateDistributions:
        self.inputs.append(model_input)
        keypoint_count = self.keypoint_count
        horizontal = numpy.zeros(
            (1, keypoint_count, self.column_bin_count), dtype=numpy.float32
        )
        vertical = numpy.zeros(
            (1, keypoint_count, self.row_bin_count), dtype=numpy.float32
        )
        horizontal[0, :, self.column_bin] = self.column_score
        vertical[0, :, self.row_bin] = self.row_score
        return CoordinateDistributions(horizontal=horizontal, vertical=vertical)
