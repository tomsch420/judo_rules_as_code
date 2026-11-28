"""
Values that differ between rulebook editions, each valid from a day and set by a rule.
"""

from __future__ import annotations

import datetime
from collections import Counter
from dataclasses import dataclass

from krrood.patterns.subclass_safe_generic import SubClassSafeGeneric
from typing_extensions import Generic, TypeVar

from judo_rules_as_code.rulebook.exceptions import (
    DatedValuesShareAValidFromDay,
    NoValueInForce,
)
from judo_rules_as_code.rulebook.rule import InternationalJudoFederationRule

ParameterValue = TypeVar("ParameterValue")

# %% dated values


@dataclass(kw_only=True)
class DatedValue(Generic[ParameterValue], SubClassSafeGeneric):
    """
    A value in force from a day until the next value of its parameter becomes valid.
    """

    valid_from: datetime.date
    """
    The first day the value applies to.
    """

    value: ParameterValue
    """
    The value the rule sets.
    """

    rule: InternationalJudoFederationRule
    """
    The rule that sets the value, which an outcome depending on it names.
    """


# %% dated parameters


@dataclass(kw_only=True)
class DatedParameter(Generic[ParameterValue], SubClassSafeGeneric):
    """
    A value that differs between rulebook editions, asked for the value in force on a
    day.
    """

    dated_values: list[DatedValue[ParameterValue]]
    """
    The values the parameter has taken, no two valid from the same day.
    """

    def __post_init__(self) -> None:
        """
        :raises DatedValuesShareAValidFromDay: When two values become valid on one day.
        """
        shared_days = [
            day
            for day, count in Counter(
                dated.valid_from for dated in self.dated_values
            ).items()
            if count > 1
        ]
        if shared_days:
            raise DatedValuesShareAValidFromDay(parameter=self, day=shared_days[0])

    def value_on(self, *, day: datetime.date) -> DatedValue[ParameterValue]:
        """
        :param day: The day the value is asked for, such as the date of a contest.
        :return: The value valid on the day, with the rule that sets it.
        :raises NoValueInForce: When no value has become valid by the day.
        """
        valid = [dated for dated in self.dated_values if dated.valid_from <= day]
        if not valid:
            raise NoValueInForce(parameter=self, day=day)
        return max(valid, key=lambda dated: dated.valid_from)


# %% bound value types


@dataclass(kw_only=True)
class DurationValue(DatedValue[datetime.timedelta]):
    """
    A length of time in force from a day, such as a contest duration.
    """


@dataclass(kw_only=True)
class CountValue(DatedValue[int]):
    """
    A count in force from a day, such as the shido that make hansoku-make.
    """


@dataclass(kw_only=True)
class DurationParameter(DatedParameter[datetime.timedelta]):
    """
    A length of time that differs between rulebook editions.
    """

    dated_values: list[DurationValue]
    """
    The lengths of time the parameter has taken, no two valid from the same day.
    """


@dataclass(kw_only=True)
class CountParameter(DatedParameter[int]):
    """
    A count that differs between rulebook editions.
    """

    dated_values: list[CountValue]
    """
    The counts the parameter has taken, no two valid from the same day.
    """
