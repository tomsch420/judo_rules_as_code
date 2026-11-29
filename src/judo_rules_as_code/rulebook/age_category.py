"""
The age categories the refereeing rules set a contest duration for.
"""

from __future__ import annotations

from enum import Enum, auto

from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter

# %% age categories


class AgeCategory(Enum):
    """
    The age category of a competition, which decides how long its contests last.
    """

    SENIOR = auto()
    """
    Senior men, women and mixed teams.
    """

    JUNIOR = auto()
    """
    Junior men, women and mixed teams, under 21.
    """

    CADET = auto()
    """
    Cadet men, women and mixed teams, under 18.
    """

    @property
    def contest_duration(self) -> RefereeingParameter:
        """
        The real contest time of regular time in the category.
        """
        return {
            AgeCategory.SENIOR: RefereeingParameter.SENIOR_CONTEST_DURATION,
            AgeCategory.JUNIOR: RefereeingParameter.JUNIOR_CONTEST_DURATION,
            AgeCategory.CADET: RefereeingParameter.CADET_CONTEST_DURATION,
        }[self]
