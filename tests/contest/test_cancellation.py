"""
Cancellations, which withdraw an expressed opinion from the moment they are announced
while the timeline keeps it.
"""

from __future__ import annotations

import datetime

import pytest

from judo_rules_as_code.contest.athlete import Competitor
from judo_rules_as_code.contest.event import (
    Cancellation,
    Shido,
)
from judo_rules_as_code.contest.exceptions import CancellationBeforeOpinion
from judo_rules_as_code.contest.timeline import ContestTimeline

# %% standing opinions


def test_a_cancelled_opinion_stands_until_its_cancellation(
    waza_ari_replaced_by_yuko: ContestTimeline,
):
    """
    Between the waza-ari and its cancellation the waza-ari and the shido stand.
    """
    _, waza_ari, _, shido, cancellation, _, _ = waza_ari_replaced_by_yuko.events

    standing = waza_ari_replaced_by_yuko.standing_opinions(
        moment=cancellation.announced_at - datetime.timedelta(seconds=1)
    )

    assert standing == [waza_ari, shido]


def test_a_replacement_stands_in_place_of_the_cancelled_opinion(
    waza_ari_replaced_by_yuko: ContestTimeline,
):
    """
    After the cancellation and the yuko given in its place, the yuko and the shido
    stand, and the timeline still holds the waza-ari the referee first gave.
    """
    _, waza_ari, _, shido, _, yuko, hajime = waza_ari_replaced_by_yuko.events

    standing = waza_ari_replaced_by_yuko.standing_opinions(moment=hajime.announced_at)

    assert standing == [shido, yuko]
    assert waza_ari in waza_ari_replaced_by_yuko.events


# %% cancellations out of order


def test_a_cancellation_cannot_precede_its_opinion(blue_competitor: Competitor):
    """
    An opinion cannot be withdrawn before the referee expressed it.
    """
    shido = Shido(
        announced_at=datetime.timedelta(seconds=30), athlete=blue_competitor.athlete
    )

    with pytest.raises(CancellationBeforeOpinion):
        Cancellation(announced_at=datetime.timedelta(seconds=20), cancelled=shido)
