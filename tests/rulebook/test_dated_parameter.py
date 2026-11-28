"""
Values that differ between rulebook editions, asked for the value in force on a day.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.rulebook.dated_parameter import (
    CountParameter,
    CountValue,
)
from judo_rules_as_code.rulebook.edition import RulebookPublication
from judo_rules_as_code.rulebook.exceptions import (
    DatedValuesShareAValidFromDay,
    NoValueInForce,
)
from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% fixtures


@pytest.fixture
def first_day() -> datetime.date:
    """
    The day the earlier of two values becomes valid.
    """
    return datetime.date(2026, 1, 21)


@pytest.fixture
def two_dated_values(first_day: datetime.date) -> CountParameter:
    """
    A count of shido valid from :func:`first_day` and a changed count valid a year
    later.
    """
    return CountParameter(
        dated_values=[
            CountValue(
                valid_from=first_day.replace(year=first_day.year + 1),
                value=4,
                rule=RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE,
            ),
            CountValue(
                valid_from=first_day,
                value=3,
                rule=RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE,
            ),
        ]
    )


# %% value in force


def test_the_value_in_force_is_the_latest_valid_on_the_day(
    two_dated_values: CountParameter, first_day: datetime.date
):
    """
    Between the two valid-from days the earlier value holds, from the later one on the
    later value, whatever order the values were given in.
    """
    earlier, later = sorted(
        two_dated_values.dated_values, key=lambda dated: dated.valid_from
    )

    assert two_dated_values.value_on(day=first_day) is earlier
    assert (
        two_dated_values.value_on(day=later.valid_from - datetime.timedelta(days=1))
        is earlier
    )
    assert two_dated_values.value_on(day=later.valid_from) is later


def test_no_value_is_in_force_before_the_first(
    two_dated_values: CountParameter, first_day: datetime.date
):
    """
    A day before every valid-from day has no value, rather than the earliest one.
    """
    with pytest.raises(NoValueInForce):
        two_dated_values.value_on(day=first_day - datetime.timedelta(days=1))


def test_two_values_cannot_become_valid_on_the_same_day(first_day: datetime.date):
    """
    Two values valid from one day leave the value of that day undecided.
    """
    with pytest.raises(DatedValuesShareAValidFromDay):
        CountParameter(
            dated_values=[
                CountValue(
                    valid_from=first_day,
                    value=value,
                    rule=RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE,
                )
                for value in (3, 4)
            ]
        )


# %% refereeing parameters of the 2025 to 2028 edition


def test_a_refereeing_parameter_is_quoted_from_the_publication_it_is_valid_from():
    """
    Each value of the refereeing rules becomes valid on the version date of the
    publication its rule is quoted from.
    """
    for parameter in RefereeingParameter:
        for dated in parameter.value.dated_values:
            assert dated.valid_from == dated.rule.publication.version_date


def test_the_third_shido_is_hansoku_make_in_2026():
    """
    Article 18.1 of the 2025 to 2028 refereeing rules: the third shido is hansoku-make.
    """
    publication = RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026

    dated = RefereeingParameter.SHIDO_COUNT_FOR_HANSOKU_MAKE.value.value_on(
        day=publication.version_date
    )

    assert (dated.value, dated.rule) == (
        3,
        RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE,
    )


def test_osaekomi_times_rise_from_yuko_to_ippon():
    """
    Article 7: a hold scores yuko before waza-ari, and waza-ari before ippon.
    """
    day = RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026.version_date

    times = [
        parameter.value.value_on(day=day).value
        for parameter in (
            RefereeingParameter.OSAEKOMI_TIME_FOR_YUKO,
            RefereeingParameter.OSAEKOMI_TIME_FOR_WAZA_ARI,
            RefereeingParameter.OSAEKOMI_TIME_FOR_IPPON,
        )
    ]

    assert times == [
        datetime.timedelta(seconds=5),
        datetime.timedelta(seconds=10),
        datetime.timedelta(seconds=20),
    ]
