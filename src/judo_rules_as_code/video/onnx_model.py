"""
A detection model exported to ONNX, run with onnxruntime.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

import numpy
import onnxruntime

from judo_rules_as_code.video.detection import DetectionModel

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


# %% model


@dataclass(kw_only=True)
class OnnxDetectionModel(DetectionModel):
    """
    A detection model in an ONNX file exported by Ultralytics.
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

    @property
    def class_names(self) -> list[str]:
        names_by_index = ast.literal_eval(
            self.session.get_modelmeta().custom_metadata_map["names"]
        )
        return [names_by_index[index] for index in sorted(names_by_index)]

    def infer(self, *, model_input: numpy.ndarray) -> numpy.ndarray:
        input_name = self.session.get_inputs()[0].name
        return self.session.run(None, {input_name: model_input})[0]
