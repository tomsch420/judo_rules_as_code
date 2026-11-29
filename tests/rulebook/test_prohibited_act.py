"""
The prohibited acts of Article 18, each in the group of infringements its numbered point
stands under.
"""

from __future__ import annotations

from judo_rules_as_code.rulebook.prohibited_act import (
    CompetitionContinuation,
    PenaltyGroup,
    ProhibitedAct,
)
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% groups


def test_every_act_stands_under_the_article_of_its_group():
    """
    A shido act is quoted from Article 18.1, a dangerous technique from 18.2.1 and an
    act against the spirit of judo from 18.2.2.
    """
    for act in ProhibitedAct:
        group_levels = act.group.value.article.levels
        assert act.rule.article.levels[: len(group_levels)] == group_levels


def test_every_numbered_point_of_article_18_is_an_act():
    """
    No numbered point of Article 18 is left without its prohibited act, and none has
    two.
    """
    points = [
        rule
        for rule in RefereeingRule
        if rule.article.levels[0] == 18
        and rule.paragraph is not None
        and rule.paragraph.startswith("point")
    ]

    assert sorted(act.rule.name for act in ProhibitedAct) == sorted(
        [rule.name for rule in points] + [RefereeingRule.WASTING_TIME.name]
    )


def test_direct_hansoku_make_continuation_follows_the_group():
    """
    A dangerous technique lets the athlete continue in the competition, an act against
    the spirit of judo does not, and for a slight infringement the rulebook does not
    say.
    """
    assert {
        group: group.direct_hansoku_make_continuation for group in PenaltyGroup
    } == {
        PenaltyGroup.SLIGHT_INFRINGEMENT: None,
        PenaltyGroup.DANGEROUS_TECHNIQUE: CompetitionContinuation.MAY_CONTINUE,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO: (
            CompetitionContinuation.MAY_NOT_CONTINUE
        ),
    }
