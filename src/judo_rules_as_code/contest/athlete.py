"""
The athletes of a contest: the person, and what the athlete wears and weighs in one
contest.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from enum import StrEnum

# %% person


class Gender(StrEnum):
    """
    The gender an athlete competes in, as the men's and women's categories divide
    them.
    """

    MALE = "male"
    """
    Competing in the men's categories.
    """

    FEMALE = "female"
    """
    Competing in the women's categories.
    """


class GradeKind(StrEnum):
    """
    The two scales of judo grades.
    """

    KYU = "kyu"
    """
    The student grades, counted down towards the first kyu.
    """

    DAN = "dan"
    """
    The grades of the black belt and above, counted up from the first dan.
    """


@dataclass(frozen=True, kw_only=True)
class Grade:
    """
    A judo grade, such as 1st kyu or 3rd dan.
    """

    kind: GradeKind
    """
    The scale the grade is on.
    """

    level: int
    """
    The number of the grade on its scale.
    """


@dataclass(frozen=True, kw_only=True)
class Athlete:
    """
    A judoka, with the details a competition registers about them.
    """

    family_name: str
    """
    The family name, as the athlete is listed.
    """

    given_name: str
    """
    The given name.
    """

    date_of_birth: datetime.date
    """
    The day the athlete was born, from which the age on any day follows.
    """

    gender: Gender
    """
    The gender the athlete competes in.
    """

    country_code: str
    """
    The three-letter code of the country the athlete represents, as the International
    Olympic Committee assigns it, such as ``DEN``.
    """

    club: str | None = None
    """
    The club the athlete trains at, when registered.
    """

    grade: Grade | None = None
    """
    The athlete's judo grade, when registered.
    """

    international_judo_federation_identifier: str | None = None
    """
    The identifier the International Judo Federation's database gives the athlete,
    when they have one.
    """

    def age(self, *, day: datetime.date) -> int:
        """
        :param day: The day asked for, such as the date of a contest.
        :return: The athlete's age in completed years on the day.
        """
        birthday_not_yet_reached = (day.month, day.day) < (
            self.date_of_birth.month,
            self.date_of_birth.day,
        )
        return day.year - self.date_of_birth.year - birthday_not_yet_reached


# %% contest


class JudogiColour(StrEnum):
    """
    The colour of the judogi an athlete wears in a contest.
    """

    WHITE = "white"
    """
    A white judogi.
    """

    BLUE = "blue"
    """
    A blue judogi.
    """


class BeltColour(StrEnum):
    """
    The colour of a belt a tournament hands out to tell the athletes of a contest
    apart.
    """

    WHITE = "white"
    """
    A white belt.
    """

    RED = "red"
    """
    A red belt.
    """


@dataclass(frozen=True, kw_only=True)
class Competitor:
    """
    An athlete as they compete in one contest.
    """

    athlete: Athlete
    """
    The athlete.
    """

    judogi_colour: JudogiColour
    """
    The colour of the judogi the athlete wears in the contest.
    """

    belt_colour: BeltColour | None = None
    """
    The colour of the belt the tournament hands the athlete for the contest; ``None``
    when they wear the belt of their own grade.
    """

    weigh_in_weight: float | None = None
    """
    The athlete's weight at the weigh-in before the contest, in kilograms, when
    recorded.
    """

    def looks_like(self, *, other: Competitor) -> bool:
        """
        :param other: The opponent.
        :return: Whether the two wear the same judogi and belt colour, so the referee
            cannot tell them apart.
        """
        return (self.judogi_colour, self.belt_colour) == (
            other.judogi_colour,
            other.belt_colour,
        )
