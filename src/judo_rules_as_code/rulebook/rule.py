"""
The rules of the International Judo Federation, one enum per rulebook, whose members
quote the paragraph they stand for.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from krrood.patterns.classproperty import classproperty

from judo_rules_as_code.rulebook.edition import (
    RuleEdition,
    Rulebook,
    RulebookPublication,
)

# %% article numbers


@dataclass(frozen=True, kw_only=True)
class ArticleNumber:
    """
    The number of an article, such as Article 18.1.4, which is sub-article 4 of sub-
    article 1 of Article 18.
    """

    levels: tuple[int, ...]
    """
    The number at each level, the article's own first.
    """


# %% provisions


@dataclass(frozen=True)
class Provision:
    """
    An article or one paragraph of it, as a publication words it.
    """

    publication: RulebookPublication
    """
    The document the wording is quoted from.
    """

    article: ArticleNumber
    """
    The number of the article.
    """

    paragraph: str | None
    """
    The paragraph's number or letter as the rulebook writes it, or its position in the
    article where the rulebook numbers none; ``None`` for the whole article.
    """

    title: str
    """
    The article's title.
    """

    wording: str
    """
    The text of the article or paragraph, quoted verbatim with its line breaks joined.
    """

    @property
    def edition(self) -> RuleEdition:
        """
        The edition the provision belongs to.
        """
        return self.publication.edition


# %% rules


class InternationalJudoFederationRule(Provision, Enum):
    """
    A rule of the International Judo Federation; each rulebook is an enum subclassing
    this one, which derived outcomes name as their reason.
    """

    @classproperty
    def rulebook(cls) -> Rulebook:
        """
        The rulebook the enum's rules belong to, which each rulebook's enum gives.
        """
        raise NotImplementedError


class RefereeingRule(InternationalJudoFederationRule):
    """
    A rule of the refereeing rules.
    """

    @classproperty
    def rulebook(cls) -> Rulebook:
        """
        The refereeing rules, as :meth:`InternationalJudoFederationRule.rulebook` asks.
        """
        return Rulebook.REFEREEING_RULES

    DURATION_OF_THE_CONTEST = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(6,)),
        "1",
        "Duration of the Contest",
        "The duration of the contests and the paperwork shall be determined according "
        "to the rules of the competition. For all IJF competitions the time duration of "
        "the contests will be: Senior men and women/mixed teams: 4 minutes real contest "
        "time Junior under 21 men and women/mixed teams: 4 minutes real contest time "
        "Cadet under 18 men and women/mixed teams: 4 minutes real contest time It is "
        "recommended that these times should be used by national federations for "
        "competitions for seniors, juniors and cadets.",
    )
    """
    The contest lasts four minutes for seniors, juniors and cadets.
    """
    OSAEKOMI_TIME_FOR_IPPON = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(7,)),
        "a",
        "Osaekomi Time",
        "Ippon: 20 seconds.",
    )
    """
    A hold scores ippon after twenty seconds.
    """
    OSAEKOMI_TIME_FOR_WAZA_ARI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(7,)),
        "b",
        "Osaekomi Time",
        "Waza-ari: 10 seconds or more but less than 20 seconds (10-19 seconds).",
    )
    """
    A hold scores waza-ari from ten seconds on.
    """
    OSAEKOMI_TIME_FOR_YUKO = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(7,)),
        "c",
        "Osaekomi Time",
        "Yuko: 5 seconds or more but less than 10 seconds (5-9 seconds).",
    )
    """
    A hold scores yuko from five seconds on.
    """
    SHIDO_COUNT_FOR_HANSOKU_MAKE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1)),
        "2",
        "Shido (Slight Infringements Group)",
        "Two shido will be given as warnings and the third will be hansoku-make, the "
        "athlete is disqualified and can continue in the competition, if applicable.",
    )
    """
    The third shido is hansoku-make.
    """
