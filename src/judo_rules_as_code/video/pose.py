"""
The body keypoints of a person in a frame, estimated by a pose model from the box the
person was detected in.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import IntEnum

import cv2
import numpy

from judo_rules_as_code.video.detection import BoundingBox
from judo_rules_as_code.video.recording import VideoFrame

# %% keypoints


class BodyKeypoint(IntEnum):
    """
    A point of the body a pose model locates, valued as its position in the model's
    output, in the order of the COCO keypoints. Left and right are the person's own.
    """

    NOSE = 0
    """
    The tip of the nose.
    """

    LEFT_EYE = 1
    """
    The left eye.
    """

    RIGHT_EYE = 2
    """
    The right eye.
    """

    LEFT_EAR = 3
    """
    The left ear.
    """

    RIGHT_EAR = 4
    """
    The right ear.
    """

    LEFT_SHOULDER = 5
    """
    The left shoulder joint.
    """

    RIGHT_SHOULDER = 6
    """
    The right shoulder joint.
    """

    LEFT_ELBOW = 7
    """
    The left elbow.
    """

    RIGHT_ELBOW = 8
    """
    The right elbow.
    """

    LEFT_WRIST = 9
    """
    The left wrist.
    """

    RIGHT_WRIST = 10
    """
    The right wrist.
    """

    LEFT_HIP = 11
    """
    The left hip joint.
    """

    RIGHT_HIP = 12
    """
    The right hip joint.
    """

    LEFT_KNEE = 13
    """
    The left knee.
    """

    RIGHT_KNEE = 14
    """
    The right knee.
    """

    LEFT_ANKLE = 15
    """
    The left ankle.
    """

    RIGHT_ANKLE = 16
    """
    The right ankle.
    """


@dataclass(frozen=True, kw_only=True)
class LocatedPoint:
    """
    Where a pose model locates one of its keypoints in a frame.
    """

    x: float
    """
    The column, in pixels from the frame's left edge.
    """

    y: float
    """
    The row, in pixels from the frame's top edge.
    """

    confidence: float
    """
    The model's score for the location, between 0 and 1.
    """


@dataclass(frozen=True, kw_only=True)
class Keypoint(LocatedPoint):
    """
    Where a pose model locates one point of the body in a frame.
    """

    body_keypoint: BodyKeypoint
    """
    The point of the body.
    """


@dataclass(frozen=True, kw_only=True)
class BodyPose:
    """
    The keypoints of one person in one frame.
    """

    keypoints: list[Keypoint]
    """
    One keypoint for each :class:`BodyKeypoint`, in their order.
    """

    def keypoint(self, *, body_keypoint: BodyKeypoint) -> Keypoint:
        """
        :param body_keypoint: The point of the body asked for.
        :return: Where the model locates it.
        """
        return self.keypoints[body_keypoint]


# %% model


@dataclass(frozen=True, kw_only=True)
class CoordinateDistributions:
    """
    A pose model's output: for each keypoint, a score for each column and for each row
    of the model input, both subdivided into bins finer than a pixel.
    """

    horizontal: numpy.ndarray
    """
    The scores of the columns, of shape one by keypoints by column bins.
    """

    vertical: numpy.ndarray
    """
    The scores of the rows, of shape one by keypoints by row bins.
    """


@dataclass(kw_only=True)
class PoseModel(ABC):
    """
    A pose model in the output format of RTMPose, locating each keypoint by classifying
    its column and its row.
    """

    @abstractmethod
    def infer(self, *, model_input: numpy.ndarray) -> CoordinateDistributions:
        """
        :param model_input: A batch of one crop of a person, as channels of red, green
            and blue normalised by the ImageNet mean and standard deviation.
        :return: The scores of each keypoint's column and row.
        """


# %% crop


@dataclass(frozen=True, kw_only=True)
class PersonCrop:
    """
    The part of a frame around a detected person, scaled to a pose model's input: the
    box enlarged, then widened or heightened to the input's aspect ratio, centred on
    the box.
    """

    image: numpy.ndarray
    """
    The crop in blue, green and red.
    """

    centre_x: float
    """
    The frame column the crop is centred on.
    """

    centre_y: float
    """
    The frame row the crop is centred on.
    """

    frame_pixels_per_crop_pixel: float
    """
    How many pixels of the frame one pixel of the crop spans.
    """

    @classmethod
    def from_bounding_box(
        cls,
        *,
        frame: VideoFrame,
        bounding_box: BoundingBox,
        width: int,
        height: int,
        box_padding: float,
    ) -> PersonCrop:
        """
        :param frame: The frame the person is in.
        :param bounding_box: The box the person was detected in.
        :param width: The width of the crop.
        :param height: The height of the crop.
        :param box_padding: The factor the box is enlarged by.
        :return: The crop.
        """
        centre_x = (bounding_box.left + bounding_box.right) / 2
        centre_y = (bounding_box.top + bounding_box.bottom) / 2
        frame_pixels_per_crop_pixel = max(
            (bounding_box.right - bounding_box.left) * box_padding / width,
            (bounding_box.bottom - bounding_box.top) * box_padding / height,
        )
        crop_pixels_per_frame_pixel = 1 / frame_pixels_per_crop_pixel
        frame_to_crop = numpy.array(
            [
                [
                    crop_pixels_per_frame_pixel,
                    0,
                    width / 2 - centre_x * crop_pixels_per_frame_pixel,
                ],
                [
                    0,
                    crop_pixels_per_frame_pixel,
                    height / 2 - centre_y * crop_pixels_per_frame_pixel,
                ],
            ]
        )
        return cls(
            image=cv2.warpAffine(
                frame.image, frame_to_crop, (width, height), flags=cv2.INTER_LINEAR
            ),
            centre_x=centre_x,
            centre_y=centre_y,
            frame_pixels_per_crop_pixel=frame_pixels_per_crop_pixel,
        )

    def to_frame_columns(self, *, crop_columns: numpy.ndarray) -> numpy.ndarray:
        """
        :param crop_columns: Columns of the crop.
        :return: The same columns in the frame.
        """
        crop_width = self.image.shape[1]
        return self.centre_x + (crop_columns - crop_width / 2) * (
            self.frame_pixels_per_crop_pixel
        )

    def to_frame_rows(self, *, crop_rows: numpy.ndarray) -> numpy.ndarray:
        """
        :param crop_rows: Rows of the crop.
        :return: The same rows in the frame.
        """
        crop_height = self.image.shape[0]
        return self.centre_y + (crop_rows - crop_height / 2) * (
            self.frame_pixels_per_crop_pixel
        )

    def to_model_input(
        self,
        *,
        mean: tuple[float, float, float] = (123.675, 116.28, 103.53),
        standard_deviation: tuple[float, float, float] = (58.395, 57.12, 57.375),
    ) -> numpy.ndarray:
        """
        :param mean: The mean of each of red, green and blue over ImageNet.
        :param standard_deviation: The standard deviation of each over ImageNet.
        :return: The model input :meth:`PoseModel.infer` takes.
        """
        red_green_blue = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB).astype(
            numpy.float32
        )
        normalised = (red_green_blue - numpy.array(mean)) / numpy.array(
            standard_deviation
        )
        return normalised.transpose(2, 0, 1)[numpy.newaxis].astype(numpy.float32)


# %% estimator


@dataclass(kw_only=True)
class PoseEstimator:
    """
    Estimates the body keypoints of a detected person.
    """

    model: PoseModel
    """
    The pose model.
    """

    input_width: int = 192
    """
    The width of the crop the model takes.
    """

    input_height: int = 256
    """
    The height of the crop the model takes.
    """

    box_padding: float = 1.25
    """
    The factor the detected box is enlarged by before cropping, RTMPose's own.
    """

    bins_per_pixel: float = 2.0
    """
    How many bins of the model's distributions one pixel of the crop spans.
    """

    def estimate_pose(
        self, *, frame: VideoFrame, bounding_box: BoundingBox
    ) -> BodyPose:
        """
        :param frame: The frame the person is in.
        :param bounding_box: The box the person was detected in.
        :return: The person's keypoints in the pixels of the frame.
        """
        return BodyPose(
            keypoints=[
                Keypoint(
                    body_keypoint=body_keypoint,
                    x=point.x,
                    y=point.y,
                    confidence=point.confidence,
                )
                for body_keypoint, point in zip(
                    BodyKeypoint,
                    self.locate_points(frame=frame, bounding_box=bounding_box),
                )
            ]
        )

    def locate_points(
        self, *, frame: VideoFrame, bounding_box: BoundingBox
    ) -> list[LocatedPoint]:
        """
        :param frame: The frame the person or the body part is in.
        :param bounding_box: The box around it.
        :return: Each of the model's keypoints in the pixels of the frame, in the
            model's order.
        """
        crop = PersonCrop.from_bounding_box(
            frame=frame,
            bounding_box=bounding_box,
            width=self.input_width,
            height=self.input_height,
            box_padding=self.box_padding,
        )
        distributions = self.model.infer(model_input=crop.to_model_input())
        horizontal = distributions.horizontal[0]
        vertical = distributions.vertical[0]
        frame_x = crop.to_frame_columns(
            crop_columns=horizontal.argmax(axis=1) / self.bins_per_pixel
        )
        frame_y = crop.to_frame_rows(
            crop_rows=vertical.argmax(axis=1) / self.bins_per_pixel
        )
        confidences = numpy.minimum(horizontal.max(axis=1), vertical.max(axis=1))
        return [
            LocatedPoint(x=float(column), y=float(row), confidence=float(confidence))
            for column, row, confidence in zip(frame_x, frame_y, confidences)
        ]
