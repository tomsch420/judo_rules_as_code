"""
The rulebooks of the International Judo Federation, their editions and the published
documents their rules are quoted from.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from enum import Enum, StrEnum

# %% rulebooks


class Rulebook(StrEnum):
    """
    A rulebook of the International Judo Federation, valued by its title.
    """

    REFEREEING_RULES = "Refereeing Rules"
    """
    The refereeing rules, part D of the Sport and Organisation Rules.
    """


# %% editions


@dataclass(frozen=True)
class OlympicCycle:
    """
    The calendar years of one Olympic cycle, both included.
    """

    first_year: int
    """
    The year the cycle begins in.
    """

    last_year: int
    """
    The year of the Olympic Games that close the cycle.
    """


class RuleEdition(OlympicCycle, Enum):
    """
    An edition of the rules, which the International Judo Federation issues for one
    Olympic cycle and may amend within it.
    """

    YEARS_2025_TO_2028 = (2025, 2028)
    """
    The edition of the cycle closed by the Olympic Games of 2028.
    """


# %% publications


@dataclass(frozen=True)
class Publication:
    """
    A document the International Judo Federation published, which a rule cites as its
    source.
    """

    title: str
    """
    The title the document carries.
    """

    edition: RuleEdition
    """
    The edition the document states.
    """

    version_date: datetime.date
    """
    The date of the version, as the document is titled with it.
    """

    source_url: str
    """
    Where the International Judo Federation offers the document for download.
    """


class RulebookPublication(Publication, Enum):
    """
    A version of a document of the International Judo Federation that the rules in code
    are quoted from.
    """

    SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026 = (
        "IJF Sport and Organisation Rules (SOR) Version - 21.01.2026 - ENG",
        RuleEdition.YEARS_2025_TO_2028,
        datetime.date(2026, 1, 21),
        "https://78884ca60822a34fb0e6-082b8fd5551e97bc65e327988b444396.ssl.cf3.rackcdn.com"
        "/up/2026/07/IJF_SOR_Refereeing_Rules_Versi-1784287698.pdf",
    )
    """
    The Sport and Organisation Rules with the refereeing rules of the 2025 to 2028
    edition as its part D.
    """
