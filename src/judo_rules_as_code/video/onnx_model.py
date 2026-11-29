"""
A detection model exported to ONNX, run with onnxruntime.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path

import numpy
import onnxruntime

from judo_rules_as_code.video.detection import DetectionModel

# %% model


@dataclass(kw_only=True)
class OnnxDetectionModel(DetectionModel):
    """
    A detection model in an ONNX file exported by Ultralytics, run on the fastest
    execution provider onnxruntime offers on this machine.
    """

    path: Path
    """
    The ONNX file.
    """

    session: onnxruntime.InferenceSession = field(init=False, repr=False)
    """
    The loaded model.
    """

    def __post_init__(self) -> None:
        self.session = onnxruntime.InferenceSession(
            str(self.path), providers=onnxruntime.get_available_providers()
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
