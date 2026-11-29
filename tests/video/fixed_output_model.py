"""
A detection model whose raw output a test fixes, and the candidate boxes that output is
built from.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy

from judo_rules_as_code.video.detection import DetectionModel, PersonRole

# %% detection model


@dataclass(kw_only=True)
class FixedOutputModel(DetectionModel):
    """
    A detection model that returns the output it is given and keeps the inputs it was
    asked about.
    """

    output: numpy.ndarray
    """
    The raw output returned for every input.
    """

    names: list[str] = field(
        default_factory=lambda: [role.value for role in PersonRole]
    )
    """
    The class names, in the order of their scores in :attr:`output`.
    """

    inputs: list[numpy.ndarray] = field(default_factory=list)
    """
    The model inputs received, in order.
    """

    @property
    def class_names(self) -> list[str]:
        return self.names

    def infer(self, *, model_input: numpy.ndarray) -> numpy.ndarray:
        self.inputs.append(model_input)
        return self.output


@dataclass(frozen=True, kw_only=True)
class Candidate:
    """
    One candidate box of a raw model output, in the pixels of the square model input.
    """

    centre_x: float
    """
    The column of the box's centre.
    """

    centre_y: float
    """
    The row of the box's centre.
    """

    width: float
    """
    The box's width.
    """

    height: float
    """
    The box's height.
    """

    role: PersonRole
    """
    The class scored.
    """

    score: float
    """
    The score of that class; every other class scores 0.
    """


def raw_output(
    *, candidates: list[Candidate], candidate_count: int = 8400
) -> numpy.ndarray:
    """
    :param candidates: The candidates with a score; every other candidate scores 0.
    :param candidate_count: The number of candidate boxes a model of input side 640
        gives.
    :return: The output of a model whose classes are the person roles in their
        declared order.
    """
    roles = list(PersonRole)
    output = numpy.zeros((1, 4 + len(roles), candidate_count), dtype=numpy.float32)
    for index, candidate in enumerate(candidates):
        output[0, :4, index] = (
            candidate.centre_x,
            candidate.centre_y,
            candidate.width,
            candidate.height,
        )
        output[0, 4 + roles.index(candidate.role), index] = candidate.score
    return output
