"""
The referee and the athletes found in a frame of a contest video by an object detection
model.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum

import cv2
import numpy

from judo_rules_as_code.video.exceptions import UnknownPersonClass
from judo_rules_as_code.video.recording import VideoFrame

# %% people


class PersonRole(StrEnum):
    """
    Who a person on the mat is, valued as the class names of the detection model of
    Santos et al.
    """

    REFEREE = "referee"
    """
    The referee on the mat.
    """

    ATHLETE_IN_BLUE = "athlete_blue"
    """
    An athlete wearing a blue judogi.
    """

    ATHLETE_IN_WHITE = "athlete_white"
    """
    An athlete wearing a white judogi.
    """


@dataclass(frozen=True, kw_only=True)
class BoundingBox:
    """
    An upright rectangle around something in a frame, in pixels from the frame's top
    left corner.
    """

    left: float
    """
    The column of the rectangle's left edge.
    """

    top: float
    """
    The row of the rectangle's top edge.
    """

    right: float
    """
    The column of the rectangle's right edge.
    """

    bottom: float
    """
    The row of the rectangle's bottom edge.
    """

    @property
    def area(self) -> float:
        """
        The rectangle's area in square pixels.
        """
        return max(self.right - self.left, 0) * max(self.bottom - self.top, 0)

    def intersection_over_union(self, *, other: BoundingBox) -> float:
        """
        :param other: Another rectangle in the same frame.
        :return: The area the two share over the area they cover together, 0 for
            rectangles apart and 1 for the same rectangle.
        """
        shared = BoundingBox(
            left=max(self.left, other.left),
            top=max(self.top, other.top),
            right=min(self.right, other.right),
            bottom=min(self.bottom, other.bottom),
        ).area
        covered = self.area + other.area - shared
        if covered == 0:
            return 0.0
        return shared / covered


@dataclass(frozen=True, kw_only=True)
class DetectedPerson:
    """
    A person the detection model found in a frame.
    """

    role: PersonRole
    """
    Who the model takes the person to be.
    """

    bounding_box: BoundingBox
    """
    Where the person is in the frame.
    """

    confidence: float
    """
    The model's score for the person and their role, between 0 and 1.
    """


# %% model


@dataclass(kw_only=True)
class DetectionModel(ABC):
    """
    An object detection model in the output format of Ultralytics YOLO: one row per
    candidate box, holding its centre, width and height and a score for each class.
    """

    @property
    @abstractmethod
    def class_names(self) -> list[str]:
        """
        The names of the model's classes, in the order of their scores in the output.
        """

    @abstractmethod
    def infer(self, *, model_input: numpy.ndarray) -> numpy.ndarray:
        """
        :param model_input: A batch of one square image, as channels of red, green and
            blue scaled to between 0 and 1.
        :return: The raw output, of shape one by four plus the number of classes by the
            number of candidate boxes, in the pixels of the square input.
        """

    def roles(self) -> list[PersonRole]:
        """
        :return: The role of each class, in the order of :attr:`class_names`.
        """
        known_names = {role.value for role in PersonRole}
        for class_name in self.class_names:
            if class_name not in known_names:
                raise UnknownPersonClass(class_name=class_name)
        return [PersonRole(class_name) for class_name in self.class_names]


# %% letterbox


@dataclass(frozen=True, kw_only=True)
class Letterbox:
    """
    A frame scaled to fit a square model input without distortion, centred, with the
    rest of the square padded in grey.
    """

    scale: float
    """
    The factor the frame's sides are multiplied by.
    """

    left_padding: int
    """
    The columns of grey left of the scaled frame.
    """

    top_padding: int
    """
    The rows of grey above the scaled frame.
    """

    frame_width: int
    """
    The width of the original frame.
    """

    frame_height: int
    """
    The height of the original frame.
    """

    @classmethod
    def from_frame_size(
        cls, *, frame_width: int, frame_height: int, input_size: int
    ) -> Letterbox:
        """
        :param frame_width: The width of the frame.
        :param frame_height: The height of the frame.
        :param input_size: The side of the square model input.
        :return: The letterbox fitting the frame into the input, centred as Ultralytics
            centres it.
        """
        scale = min(input_size / frame_width, input_size / frame_height)
        scaled_width = round(frame_width * scale)
        scaled_height = round(frame_height * scale)
        return cls(
            scale=scale,
            left_padding=round((input_size - scaled_width) / 2 - 0.1),
            top_padding=round((input_size - scaled_height) / 2 - 0.1),
            frame_width=frame_width,
            frame_height=frame_height,
        )

    def to_model_input(
        self, *, image: numpy.ndarray, input_size: int, padding_grey: int = 114
    ) -> numpy.ndarray:
        """
        :param image: The frame's picture in blue, green and red.
        :param input_size: The side of the square model input.
        :param padding_grey: The grey level of the padding, Ultralytics' own.
        :return: The model input :meth:`DetectionModel.infer` takes.
        """
        scaled_width = round(self.frame_width * self.scale)
        scaled_height = round(self.frame_height * self.scale)
        scaled = cv2.resize(
            image, (scaled_width, scaled_height), interpolation=cv2.INTER_LINEAR
        )
        square = cv2.copyMakeBorder(
            scaled,
            self.top_padding,
            input_size - scaled_height - self.top_padding,
            self.left_padding,
            input_size - scaled_width - self.left_padding,
            cv2.BORDER_CONSTANT,
            value=(padding_grey, padding_grey, padding_grey),
        )
        red_green_blue = cv2.cvtColor(square, cv2.COLOR_BGR2RGB)
        channels_first = red_green_blue.transpose(2, 0, 1)
        return (channels_first[numpy.newaxis] / 255.0).astype(numpy.float32)

    def to_frame_box(
        self, *, left: float, top: float, right: float, bottom: float
    ) -> BoundingBox:
        """
        :param left: The left edge in the pixels of the model input.
        :param top: The top edge in the pixels of the model input.
        :param right: The right edge in the pixels of the model input.
        :param bottom: The bottom edge in the pixels of the model input.
        :return: The same box in the pixels of the frame, cut to the frame's edges.
        """
        return BoundingBox(
            left=float(
                numpy.clip((left - self.left_padding) / self.scale, 0, self.frame_width)
            ),
            top=float(
                numpy.clip((top - self.top_padding) / self.scale, 0, self.frame_height)
            ),
            right=float(
                numpy.clip(
                    (right - self.left_padding) / self.scale, 0, self.frame_width
                )
            ),
            bottom=float(
                numpy.clip(
                    (bottom - self.top_padding) / self.scale, 0, self.frame_height
                )
            ),
        )


# %% detector


@dataclass(kw_only=True)
class PersonDetector:
    """
    Finds the referee and the athletes in the frames of a contest video.
    """

    model: DetectionModel
    """
    The detection model whose classes are the person roles.
    """

    input_size: int = 640
    """
    The side of the square input the model was exported for.
    """

    confidence_threshold: float = 0.25
    """
    The least score a person is reported at; Ultralytics' default.
    """

    overlap_threshold: float = 0.45
    """
    The intersection over union above which, of two boxes of one role, only the
    higher scored is kept; Ultralytics' default.
    """

    def detect_people(self, *, frame: VideoFrame) -> list[DetectedPerson]:
        """
        :param frame: The frame to look at.
        :return: The people found, the highest scored first.
        """
        frame_height, frame_width = frame.image.shape[:2]
        letterbox = Letterbox.from_frame_size(
            frame_width=frame_width,
            frame_height=frame_height,
            input_size=self.input_size,
        )
        output = self.model.infer(
            model_input=letterbox.to_model_input(
                image=frame.image, input_size=self.input_size
            )
        )
        candidates = output[0].T
        class_scores = candidates[:, 4:]
        class_indices = class_scores.argmax(axis=1)
        confidences = class_scores.max(axis=1)
        centre_x, centre_y, width, height = candidates[:, :4].T
        kept = cv2.dnn.NMSBoxesBatched(
            numpy.stack(
                [centre_x - width / 2, centre_y - height / 2, width, height], axis=1
            ).tolist(),
            confidences.tolist(),
            class_indices.tolist(),
            self.confidence_threshold,
            self.overlap_threshold,
        )
        roles = self.model.roles()
        people = [
            DetectedPerson(
                role=roles[class_indices[index]],
                bounding_box=letterbox.to_frame_box(
                    left=centre_x[index] - width[index] / 2,
                    top=centre_y[index] - height[index] / 2,
                    right=centre_x[index] + width[index] / 2,
                    bottom=centre_y[index] + height[index] / 2,
                ),
                confidence=float(confidences[index]),
            )
            for index in numpy.asarray(kept, dtype=int).flatten()
        ]
        return sorted(people, key=lambda person: person.confidence, reverse=True)
