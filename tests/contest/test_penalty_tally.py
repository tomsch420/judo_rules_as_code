"""
An athlete's standing penalties at a moment: the shido count, and hansoku-make by the
shido limit or, with priority over it, a direct hansoku-make.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import Cancellation, Hajime, HansokuMake, Shido
from judo_rules_as_code.contest.exceptions import (
    ContinuationAfterSlightInfringementIsUnsettled,
    DirectHansokuMakeGivenTwice,
    PenaltyCancellationRuleIsUnsettled,
    ShidoForGraveInfringement,
)
from judo_rules_as_code.rulebook.age_category import AgeCategory
from judo_rules_as_code.contest.timeline import (
    ContestTimeline,
    DirectHansokuMake,
    IndirectHansokuMake,
)
from judo_rules_as_code.rulebook.prohibited_act import (
    CompetitionContinuation,
    PenaltyGroup,
    ProhibitedAct,
)
from judo_rules_as_code.rulebook.refereeing_parameter import RefereeingParameter
from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% shido count


def test_two_shido_are_not_hansoku_make(
    three_shido: ContestTimeline, blue_competitor: Competitor
):
    """
    Before the third shido, the athlete in blue has two shido, each named with its act,
    and no hansoku-make.
    """
    timeline = three_shido
    first, second = timeline.events[2], timeline.events[5]

    tally = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=second.announced_at
    )

    assert tally.shido_count().count == 2
    assert tally.shido_count().rules == [
        PenaltyGroup.SLIGHT_INFRINGEMENT.value,
        first.prohibited_act.rule,
        second.prohibited_act.rule,
    ]
    assert tally.hansoku_make() is None


def test_a_shido_without_its_act_names_the_slight_infringements_group(
    kawazu_gake_after_a_shido: ContestTimeline, blue_competitor: Competitor
):
    """
    A shido whose reason the record does not give is penalised by the rule of slight
    infringements alone.
    """
    shido = kawazu_gake_after_a_shido.events[2]

    assert shido.penalising_rules() == [PenaltyGroup.SLIGHT_INFRINGEMENT.value]


# %% indirect hansoku-make


def test_the_third_shido_is_hansoku_make(
    three_shido: ContestTimeline, blue_competitor: Competitor
):
    """
    The third shido reaches the shido limit in force on the contest date: indirect
    hansoku-make, after which the athlete may continue in the competition.
    """
    timeline = three_shido
    shido = [event for event in timeline.events if isinstance(event, Shido)]
    shido_limit = RefereeingParameter.SHIDO_COUNT_FOR_HANSOKU_MAKE.value.value_on(
        day=timeline.contest_date
    )

    hansoku_make = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
    ).hansoku_make()

    assert isinstance(hansoku_make, IndirectHansokuMake)
    assert hansoku_make.penalties() == shido
    assert hansoku_make.rules() == [
        PenaltyGroup.SLIGHT_INFRINGEMENT.value,
        *[event.prohibited_act.rule for event in shido],
        shido_limit.rule,
        RefereeingRule.INDIRECT_OR_DIRECT_HANSOKU_MAKE,
    ]
    assert hansoku_make.continuation().continuation is (
        CompetitionContinuation.MAY_CONTINUE
    )
    assert hansoku_make.continuation().rules == [shido_limit.rule]


# %% direct hansoku-make


def test_kawazu_gake_is_hansoku_make_that_ends_the_competition(
    kawazu_gake_after_a_shido: ContestTimeline, blue_competitor: Competitor
):
    """
    A direct hansoku-make for kawazu-gake, an act against the spirit of judo, bars the
    athlete from the rest of the competition.
    """
    timeline = kawazu_gake_after_a_shido
    direct = timeline.events[5]

    hansoku_make = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
    ).hansoku_make()

    assert hansoku_make == DirectHansokuMake(hansoku_make=direct)
    assert hansoku_make.rules() == [
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO.value,
        RefereeingRule.KAWAZU_GAKE,
        RefereeingRule.INDIRECT_OR_DIRECT_HANSOKU_MAKE,
    ]
    assert hansoku_make.continuation().continuation is (
        CompetitionContinuation.MAY_NOT_CONTINUE
    )
    assert hansoku_make.continuation().rules == [
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO.value
    ]


def test_a_head_dive_is_hansoku_make_for_the_contest_only(
    head_dive: ContestTimeline, white_competitor: Competitor
):
    """
    A direct hansoku-make for a dangerous technique lets the athlete continue in the
    competition.
    """
    hansoku_make = head_dive.penalty_tally(
        athlete=white_competitor.athlete, moment=head_dive.events[-1].announced_at
    ).hansoku_make()

    assert hansoku_make.continuation().continuation is (
        CompetitionContinuation.MAY_CONTINUE
    )
    assert hansoku_make.continuation().rules == [PenaltyGroup.DANGEROUS_TECHNIQUE.value]


def test_direct_hansoku_make_takes_priority_over_the_shido_limit(
    derogatory_gesture_after_the_third_shido: ContestTimeline,
    blue_competitor: Competitor,
):
    """
    With three shido and a direct hansoku-make standing, the direct one decides, though
    it was given last.
    """
    timeline = derogatory_gesture_after_the_third_shido
    direct = timeline.events[-1]

    hansoku_make = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=direct.announced_at
    ).hansoku_make()

    assert hansoku_make == DirectHansokuMake(hansoku_make=direct)
    assert hansoku_make.continuation().continuation is (
        CompetitionContinuation.MAY_NOT_CONTINUE
    )


def test_a_slight_infringement_can_be_hansoku_make(
    hand_forced_onto_the_face: ContestTimeline, blue_competitor: Competitor
):
    """
    A slight infringement done in an anti-sporting manner is hansoku-make by Article
    18.1's sixth paragraph.
    """
    timeline = hand_forced_onto_the_face

    hansoku_make = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
    ).hansoku_make()

    assert hansoku_make.rules() == [
        RefereeingRule.SLIGHT_INFRINGEMENT_EVALUATED_AS_HANSOKU_MAKE,
        RefereeingRule.HAND_OR_FOOT_ON_THE_FACE,
        RefereeingRule.INDIRECT_OR_DIRECT_HANSOKU_MAKE,
    ]


def test_continuing_after_hansoku_make_for_a_slight_infringement_is_unsettled(
    hand_forced_onto_the_face: ContestTimeline, blue_competitor: Competitor
):
    """
    The rulebook does not say whether an athlete given hansoku-make for a slight
    infringement may continue in the competition.
    """
    timeline = hand_forced_onto_the_face
    hansoku_make = timeline.penalty_tally(
        athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
    ).hansoku_make()

    with pytest.raises(ContinuationAfterSlightInfringementIsUnsettled):
        hansoku_make.continuation()


# %% refused records


def test_a_shido_for_a_grave_infringement_is_refused(blue_competitor: Competitor):
    """
    Kani-basami is penalised with hansoku-make, never with shido.
    """
    with pytest.raises(ShidoForGraveInfringement):
        Shido(
            announced_at=datetime.timedelta(seconds=10),
            athlete=blue_competitor.athlete,
            prohibited_act=ProhibitedAct.KANI_BASAMI,
        )


def test_two_direct_hansoku_make_are_refused(
    kawazu_gake_after_a_shido: ContestTimeline, blue_competitor: Competitor
):
    """
    Which of two direct hansoku-make decides the athlete's continuation is not settled.
    """
    timeline = ContestTimeline(
        contest_date=kawazu_gake_after_a_shido.contest_date,
        age_category=kawazu_gake_after_a_shido.age_category,
        first_called=kawazu_gake_after_a_shido.first_called,
        second_called=kawazu_gake_after_a_shido.second_called,
        events=[
            *kawazu_gake_after_a_shido.events,
            HansokuMake(
                announced_at=datetime.timedelta(seconds=95),
                athlete=blue_competitor.athlete,
                prohibited_act=ProhibitedAct.DISREGARDING_THE_REFEREE,
            ),
        ],
    )

    with pytest.raises(DirectHansokuMakeGivenTwice):
        timeline.penalty_tally(
            athlete=blue_competitor.athlete, moment=timeline.events[-1].announced_at
        )


def test_a_tally_across_a_cancelled_shido_is_unsettled(
    contest_date: datetime.date,
    age_category: AgeCategory,
    white_competitor: Competitor,
    blue_competitor: Competitor,
):
    """
    A cancelled shido would have to be named by the cancellation gesture, whose
    paragraph is not settled.
    """
    shido = Shido(
        announced_at=datetime.timedelta(seconds=10), athlete=blue_competitor.athlete
    )
    timeline = ContestTimeline(
        contest_date=contest_date,
        age_category=age_category,
        first_called=white_competitor,
        second_called=blue_competitor,
        events=[
            Hajime(announced_at=datetime.timedelta(seconds=0)),
            shido,
            Cancellation(announced_at=datetime.timedelta(seconds=20), cancelled=shido),
        ],
    )

    with pytest.raises(PenaltyCancellationRuleIsUnsettled):
        timeline.penalty_tally(
            athlete=blue_competitor.athlete, moment=datetime.timedelta(seconds=20)
        )
