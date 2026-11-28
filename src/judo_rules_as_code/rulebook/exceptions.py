"""
The exceptions raised when a dated parameter cannot give the value in force.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from typing_extensions import TYPE_CHECKING

from krrood.exceptions import DataclassException

if TYPE_CHECKING:
    from judo_rules_as_code.rulebook.dated_parameter import DatedParameter

# %% dated parameters


@dataclass(kw_only=True)
class NoValueInForce(DataclassException):
    """
    A day before every value of a dated parameter became valid.
    """

    parameter: DatedParameter
    """
    The parameter asked.
    """

    day: datetime.date
    """
    The day asked for.
    """

    def error_message(self) -> str:
        earliest = min(dated.valid_from for dated in self.parameter.dated_values)
        return (
            f"No value of {self.parameter} is in force on {self.day}; the earliest "
            f"becomes valid on {earliest}."
        )

    def suggest_correction(self) -> str:
        return (
            "Add the value of the rulebook publication in force on that day, quoted "
            "from its text, rather than extending a later one back."
        )


@dataclass(kw_only=True)
class DatedValuesShareAValidFromDay(DataclassException):
    """
    Two values of one dated parameter become valid on the same day.
    """

    parameter: DatedParameter
    """
    The parameter whose values collide.
    """

    day: datetime.date
    """
    The valid-from day the values share.
    """

    def error_message(self) -> str:
        return f"More than one value of {self.parameter} becomes valid on {self.day}."

    def suggest_correction(self) -> str:
        return "Keep the value of the publication that applies from that day only."
