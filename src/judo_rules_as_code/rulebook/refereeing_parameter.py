"""
The values of the refereeing rules that differ between editions.
"""

from __future__ import annotations

import datetime
from enum import Enum

from judo_rules_as_code.rulebook.dated_parameter import (
    CountParameter,
    CountValue,
    DurationParameter,
    DurationValue,
)
from judo_rules_as_code.rulebook.edition import RulebookPublication
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% refereeing parameters


class RefereeingParameter(Enum):
    """
    A value of the refereeing rules, valid from the version date of the publication it
    is quoted from.
    """

    SENIOR_CONTEST_DURATION = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(minutes=4),
                rule=RefereeingRule.DURATION_OF_THE_CONTEST,
            )
        ]
    )
    """
    The real contest time of senior men, women and mixed teams.
    """

    JUNIOR_CONTEST_DURATION = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(minutes=4),
                rule=RefereeingRule.DURATION_OF_THE_CONTEST,
            )
        ]
    )
    """
    The real contest time of junior men, women and mixed teams, under 21.
    """

    CADET_CONTEST_DURATION = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(minutes=4),
                rule=RefereeingRule.DURATION_OF_THE_CONTEST,
            )
        ]
    )
    """
    The real contest time of cadet men, women and mixed teams, under 18.
    """

    OSAEKOMI_TIME_FOR_IPPON = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(seconds=20),
                rule=RefereeingRule.OSAEKOMI_TIME_FOR_IPPON,
            )
        ]
    )
    """
    The time a hold lasts to score ippon.
    """

    OSAEKOMI_TIME_FOR_WAZA_ARI = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(seconds=10),
                rule=RefereeingRule.OSAEKOMI_TIME_FOR_WAZA_ARI,
            )
        ]
    )
    """
    The least time a hold lasts to score waza-ari.
    """

    OSAEKOMI_TIME_FOR_YUKO = DurationParameter(
        dated_values=[
            DurationValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=datetime.timedelta(seconds=5),
                rule=RefereeingRule.OSAEKOMI_TIME_FOR_YUKO,
            )
        ]
    )
    """
    The least time a hold lasts to score yuko.
    """

    SHIDO_COUNT_FOR_HANSOKU_MAKE = CountParameter(
        dated_values=[
            CountValue(
                valid_from=RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date,
                value=3,
                rule=RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE,
            )
        ]
    )
    """
    The count of shido that is hansoku-make.
    """
