"""
The rules of the International Judo Federation as enum members, traced to the rulebook
edition and publication they are quoted from.
"""

from __future__ import annotations

from judo_rules_as_code.rulebook.edition import (
    RuleEdition,
    Rulebook,
    RulebookPublication,
)
from judo_rules_as_code.rulebook.rule import (
    ArticleNumber,
    InternationalJudoFederationRule,
    RefereeingRule,
)

# %% refereeing rules


def test_a_refereeing_rule_is_an_international_judo_federation_rule():
    """
    Code that takes any rule of the International Judo Federation accepts a refereeing
    rule.
    """
    assert all(
        isinstance(rule, InternationalJudoFederationRule) for rule in RefereeingRule
    )


def test_every_refereeing_rule_belongs_to_the_refereeing_rules():
    """
    The rulebook of a member is the one its enum stands for.
    """
    assert {rule.rulebook for rule in RefereeingRule} == {Rulebook.REFEREEING_RULES}


def test_a_refereeing_rule_names_its_edition_through_its_publication():
    """
    The edition of a member is the one of the publication it is quoted from.
    """
    rule = RefereeingRule.OSAEKOMI_TIME_FOR_IPPON

    assert rule.edition == rule.publication.edition == RuleEdition.YEARS_2025_TO_2028


def test_a_refereeing_rule_cites_its_article_and_paragraph():
    """
    The member stands for one lettered paragraph of the article on osaekomi time.
    """
    rule = RefereeingRule.OSAEKOMI_TIME_FOR_WAZA_ARI

    assert (rule.article, rule.paragraph) == (ArticleNumber(levels=(7,)), "b")


def test_a_sub_article_is_numbered_by_each_level():
    """
    Article 18.1 is sub-article 1 of Article 18.
    """
    assert RefereeingRule.SHIDO_COUNT_FOR_HANSOKU_MAKE.article == ArticleNumber(
        levels=(18, 1)
    )


def test_an_unnumbered_part_is_cited_by_its_printed_sub_heading():
    """
    Article 14 letters the ippon evaluations in ne-waza under their sub-heading, and
    letters another list under another one.
    """
    rule = RefereeingRule.IPPON_FOR_A_HOLD

    assert (rule.article, rule.paragraph) == (
        ArticleNumber(levels=(14,)),
        "Ippon evaluation in ne-waza a)",
    )


def test_a_single_paragraph_article_is_cited_whole():
    """
    Article 16 is one paragraph, cited without a paragraph.
    """
    rule = RefereeingRule.WAZA_ARI_AWASETE_IPPON

    assert (rule.article, rule.paragraph) == (ArticleNumber(levels=(16,)), None)


def test_a_gesture_is_cited_by_the_lead_in_its_paragraph_opens_with():
    """
    Article 4 prints its gestures unnumbered, each paragraph opening with the
    announcement or action it shows, which cites it; its opening paragraph is the first.
    """
    gestures = [rule for rule in RefereeingRule if rule.article.levels == (4,)]
    opening, *described = gestures
    assert opening.paragraph == "1"
    assert all(rule.wording.startswith(rule.paragraph) for rule in described)


# %% publications


def test_the_publication_lies_in_its_edition():
    """
    A publication of an edition is dated within the years of that edition.
    """
    for publication in RulebookPublication:
        edition = publication.edition
        assert edition.first_year <= publication.version_date.year <= edition.last_year
