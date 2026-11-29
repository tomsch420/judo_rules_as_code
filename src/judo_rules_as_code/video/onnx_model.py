"""
Models exported to ONNX, run with onnxruntime.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

import numpy
import onnxruntime

from judo_rules_as_code.video.detection import DetectionModel
from judo_rules_as_code.video.pose import CoordinateDistributions, PoseModel

# %% execution providers


class ExecutionProvider(StrEnum):
    """
    The hardware onnxruntime runs a model on, valued as onnxruntime names it.
    """

    CUDA = "CUDAExecutionProvider"
    """
    An NVIDIA graphics card, through CUDA.
    """

    CPU = "CPUExecutionProvider"
    """
    The processor.
    """


# %% session


@dataclass(kw_only=True)
class OnnxModel:
    """
    A model in an ONNX file, loaded onto the most preferred hardware this machine
    offers.
    """

    path: Path
    """
    The ONNX file.
    """

    execution_providers: list[ExecutionProvider] = field(
        default_factory=lambda: [ExecutionProvider.CUDA, ExecutionProvider.CPU]
    )
    """
    The hardware to run on, the most preferred first; the model runs on the first this
    machine's onnxruntime offers.
    """

    session: onnxruntime.InferenceSession = field(init=False, repr=False)
    """
    The loaded model.
    """

    def __post_init__(self) -> None:
        onnxruntime.preload_dlls()
        available = onnxruntime.get_available_providers()
        self.session = onnxruntime.InferenceSession(
            str(self.path),
            providers=[
                provider
                for provider in self.execution_providers
                if provider in available
            ],
        )

    def compute_outputs(self, *, model_input: numpy.ndarray) -> list[numpy.ndarray]:
        """
        :param model_input: The value of the model's one input.
        :return: The model's outputs, in the order the model declares them.
        """
        input_name = self.session.get_inputs()[0].name
        return self.session.run(None, {input_name: model_input})


# %% models


@dataclass(kw_only=True)
class OnnxDetectionModel(OnnxModel, DetectionModel):
    """
    A detection model exported by Ultralytics.
    """

    @property
    def class_names(self) -> list[str]:
        names_by_index = ast.literal_eval(
            self.session.get_modelmeta().custom_metadata_map["names"]
        )
        return [names_by_index[index] for index in sorted(names_by_index)]

    def infer(self, *, model_input: numpy.ndarray) -> numpy.ndarray:
        return self.compute_outputs(model_input=model_input)[0]


@dataclass(kw_only=True)
class OnnxPoseModel(OnnxModel, PoseModel):
    """
    A pose model exported by MMDeploy from RTMPose, whose outputs are the horizontal and
    the vertical distributions in that order.
    """

    def infer(self, *, model_input: numpy.ndarray) -> CoordinateDistributions:
        horizontal, vertical = self.compute_outputs(model_input=model_input)
        return CoordinateDistributions(horizontal=horizontal, vertical=vertical)
