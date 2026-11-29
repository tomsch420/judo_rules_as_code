"""
The prohibited acts of the refereeing rules, each with the group of infringements that
decides its penalty.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from judo_rules_as_code.rulebook.rule import RefereeingRule

# %% continuation in the competition


class CompetitionContinuation(Enum):
    """
    Whether an athlete given hansoku-make may go on to their next contest in the
    competition.
    """

    MAY_CONTINUE = auto()
    """
    The athlete loses the contest and may compete on, if applicable.
    """

    MAY_NOT_CONTINUE = auto()
    """
    The athlete is out of the competition, keeping the position reached on the draw
    sheet.
    """


# %% penalty groups


class PenaltyGroup(Enum):
    """
    A group of infringements, valued by the rule that says what penalty the group
    receives.
    """

    SLIGHT_INFRINGEMENT = RefereeingRule.SHIDO_FOR_SLIGHT_INFRINGEMENTS
    """
    An infringement penalised with shido.
    """

    DANGEROUS_TECHNIQUE = RefereeingRule.HANSOKU_MAKE_FOR_DANGEROUS_TECHNIQUES
    """
    A dangerous technique, penalised with a hansoku-make after which the athlete may
    continue in the competition.
    """

    ACT_AGAINST_THE_SPIRIT_OF_JUDO = (
        RefereeingRule.HANSOKU_MAKE_AGAINST_THE_SPIRIT_OF_JUDO
    )
    """
    An act against the spirit of judo, penalised with a hansoku-make after which the
    athlete may not continue in the competition.
    """

    @property
    def direct_hansoku_make_continuation(self) -> CompetitionContinuation | None:
        """
        Whether an athlete given direct hansoku-make for an act of the group may continue
        in the competition; ``None`` for a slight infringement, where the rulebook
        leaves it to the infringement.
        """
        return {
            PenaltyGroup.SLIGHT_INFRINGEMENT: None,
            PenaltyGroup.DANGEROUS_TECHNIQUE: CompetitionContinuation.MAY_CONTINUE,
            PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO: CompetitionContinuation.MAY_NOT_CONTINUE,
        }[self]


# %% prohibited acts


@dataclass(frozen=True)
class ProhibitedActDefinition:
    """
    A prohibited act as the refereeing rules define it.
    """

    rule: RefereeingRule
    """
    The numbered point of Article 18 that prohibits the act.
    """

    group: PenaltyGroup
    """
    The group of infringements the act belongs to.
    """


class ProhibitedAct(ProhibitedActDefinition, Enum):
    """
    An act the refereeing rules prohibit, which a penalty names as its reason.
    """

    NEGATIVE_POSITION = (
        RefereeingRule.NEGATIVE_POSITION,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    An excessively defensive posture.
    """
    FALSE_ATTACK = (RefereeingRule.FALSE_ATTACK, PenaltyGroup.SLIGHT_INFRINGEMENT)
    """
    An attack without the intent to throw.
    """
    PULLING_DOWN_INTO_NE_WAZA = (
        RefereeingRule.PULLING_DOWN_INTO_NE_WAZA,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Pulling the opponent down into ne-waza against Article 10.
    """
    NO_ATTACK_AFTER_KUMIKATA = (
        RefereeingRule.NO_ATTACK_AFTER_KUMIKATA,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Making no attack within 45 seconds of kumikata.
    """
    GOING_OUTSIDE_THE_CONTEST_AREA = (
        RefereeingRule.GOING_OUTSIDE_THE_CONTEST_AREA,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Going outside the contest area intentionally without an attack.
    """
    HAND_OR_FOOT_ON_THE_FACE = (
        RefereeingRule.HAND_OR_FOOT_ON_THE_FACE,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A hand, arm, foot or leg put directly on the opponent's face.
    """
    AVOIDING_KUMIKATA = (
        RefereeingRule.AVOIDING_KUMIKATA,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Avoiding kumikata, or using a grip to bend the opponent defensively.
    """
    GRIPPING_THE_LEG_OR_BELOW_THE_BELT = (
        RefereeingRule.GRIPPING_THE_LEG_OR_BELOW_THE_BELT,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A negative jacket or below-the-belt grip, or a grip on the leg.
    """
    DUCKING_BENEATH_THE_ARM = (
        RefereeingRule.DUCKING_BENEATH_THE_ARM,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Ducking beneath the opponent's arm without an immediate attack.
    """
    HOOKING_A_LEG_BETWEEN_THE_LEGS = (
        RefereeingRule.HOOKING_A_LEG_BETWEEN_THE_LEGS,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Hooking a leg between the opponent's legs without an immediate throw.
    """
    HOLDING_THE_SLEEVE_END = (
        RefereeingRule.HOLDING_THE_SLEEVE_END,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Holding or screwing up the opponent's sleeve end defensively.
    """
    INTERLOCKING_THE_FINGERS = (
        RefereeingRule.INTERLOCKING_THE_FINGERS,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Interlocking the opponent's fingers, or taking their wrist to avoid the grip.
    """
    GRIPPING_INSIDE_THE_TROUSER_LEG = (
        RefereeingRule.GRIPPING_INSIDE_THE_TROUSER_LEG,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Gripping inside the bottom of the trouser leg in tachi-waza.
    """
    BENDING_BACK_A_FINGER = (
        RefereeingRule.BENDING_BACK_A_FINGER,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Bending back the opponent's finger to break the grip.
    """
    BREAKING_THE_GRIP_WITH_TWO_HANDS = (
        RefereeingRule.BREAKING_THE_GRIP_WITH_TWO_HANDS,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Breaking the grip with two hands without keeping a grip.
    """
    BREAKING_THE_GRIP_WITH_THE_KNEE_OR_LEG = (
        RefereeingRule.BREAKING_THE_GRIP_WITH_THE_KNEE_OR_LEG,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Breaking the grip with the knee or leg.
    """
    COVERING_THE_LAPEL = (
        RefereeingRule.COVERING_THE_LAPEL,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Covering the upper lapel to prevent the grip.
    """
    BLOCKING_THE_HAND = (
        RefereeingRule.BLOCKING_THE_HAND,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Blocking the opponent's hand.
    """
    LEG_GRABBING = (RefereeingRule.LEG_GRABBING, PenaltyGroup.SLIGHT_INFRINGEMENT)
    """
    Grabbing, blocking or pushing the opponent's leg with the hands or arms.
    """
    ENCIRCLING_WITH_THE_BELT_OR_JACKET = (
        RefereeingRule.ENCIRCLING_WITH_THE_BELT_OR_JACKET,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Encircling the opponent with the end of the belt or jacket.
    """
    JUDOGI_IN_THE_MOUTH = (
        RefereeingRule.JUDOGI_IN_THE_MOUTH,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Taking the judogi in the mouth.
    """
    FOOT_IN_THE_BELT_COLLAR_OR_LAPEL = (
        RefereeingRule.FOOT_IN_THE_BELT_COLLAR_OR_LAPEL,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A foot or leg put in the opponent's belt, collar or lapel.
    """
    SHIME_WAZA_WITH_THE_BELT_JACKET_OR_FINGERS = (
        RefereeingRule.SHIME_WAZA_WITH_THE_BELT_JACKET_OR_FINGERS,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Shime-waza with a belt, the bottom of the jacket or only the fingers.
    """
    OVER_STRETCHING_THE_LEG = (
        RefereeingRule.OVER_STRETCHING_THE_LEG,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Over-stretching the leg in osaekomi-waza, shime-waza or kansetsu-waza.
    """
    BEAR_HUG_WITH_CLASPED_HANDS = (
        RefereeingRule.BEAR_HUG_WITH_CLASPED_HANDS,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A bear hug in tachi-waza with the hands clasped into a circle.
    """
    LEGS_AROUND_THE_HEAD_IN_SHIME_WAZA = (
        RefereeingRule.LEGS_AROUND_THE_HEAD_IN_SHIME_WAZA,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Legs assisting a shime-waza around the head without the opponent's arm.
    """
    KICKING_THE_HAND_ARM_OR_LEG = (
        RefereeingRule.KICKING_THE_HAND_ARM_OR_LEG,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Kicking the opponent's hand, arm, leg or ankle without a technique.
    """
    HITTING_THE_ARM = (RefereeingRule.HITTING_THE_ARM, PenaltyGroup.SLIGHT_INFRINGEMENT)
    """
    Hitting the opponent's arm to break or avoid the grip.
    """
    STANDING_ARMLOCK_OR_STRANGLE_WITH_A_LOWER_RISK = (
        RefereeingRule.STANDING_ARMLOCK_OR_STRANGLE_WITH_A_LOWER_RISK,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Kansetsu-waza or shime-waza in tachi-waza with a lower risk of injury.
    """
    ENTANGLING_THE_LEG = (
        RefereeingRule.ENTANGLING_THE_LEG,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Entangling the leg without an immediate attack.
    """
    KATA_SANKAKU_THROW_WITH_A_LOWER_RISK = (
        RefereeingRule.KATA_SANKAKU_THROW_WITH_A_LOWER_RISK,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A kata-sankaku throw in tachi-waza with a lower risk of injury.
    """
    UNTIDY_JUDOGI = (RefereeingRule.UNTIDY_JUDOGI, PenaltyGroup.SLIGHT_INFRINGEMENT)
    """
    Leaving the judogi undone, or disarranging or retying it without permission.
    """
    RETYING_THE_HAIR_AGAIN = (
        RefereeingRule.RETYING_THE_HAIR_AGAIN,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    Retying the hair more than once in a contest.
    """
    CADET_THROWING_WITH_THE_HEAD = (
        RefereeingRule.CADET_THROWING_WITH_THE_HEAD,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A cadet using the head to throw.
    """
    CADET_DEFENDING_WITH_THE_HEAD = (
        RefereeingRule.CADET_DEFENDING_WITH_THE_HEAD,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A cadet using the head to defend.
    """
    CADET_REVERSE_SEOI_NAGE = (
        RefereeingRule.CADET_REVERSE_SEOI_NAGE,
        PenaltyGroup.SLIGHT_INFRINGEMENT,
    )
    """
    A cadet's reverse seoi-nage.
    """
    WASTING_TIME = (RefereeingRule.WASTING_TIME, PenaltyGroup.SLIGHT_INFRINGEMENT)
    """
    Wasting time between Mate and Hajime, after a first warning.
    """
    HEAD_DIVING = (RefereeingRule.HEAD_DIVING, PenaltyGroup.DANGEROUS_TECHNIQUE)
    """
    Diving onto the tatami head first while throwing.
    """
    KAWAZU_GAKE = (
        RefereeingRule.KAWAZU_GAKE,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Kawazu-gake.
    """
    KANI_BASAMI = (
        RefereeingRule.KANI_BASAMI,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Kani-basami.
    """
    DO_JIME = (RefereeingRule.DO_JIME, PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO)
    """
    Do-jime.
    """
    ASHI_GARAMI = (
        RefereeingRule.ASHI_GARAMI,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Ashi-garami.
    """
    STANDING_ARMLOCK_OR_STRANGLE_WITH_A_HIGHER_RISK = (
        RefereeingRule.STANDING_ARMLOCK_OR_STRANGLE_WITH_A_HIGHER_RISK,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Kansetsu-waza or shime-waza in tachi-waza with a higher risk of injury.
    """
    REAPING_THE_STANDING_LEG_FROM_BEHIND = (
        RefereeingRule.REAPING_THE_STANDING_LEG_FROM_BEHIND,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Uke reaping tori's standing leg from the inside from behind.
    """
    ENDANGERING_THE_OPPONENT = (
        RefereeingRule.ENDANGERING_THE_OPPONENT,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    An action that may endanger or injure the opponent's neck or spine.
    """
    KATA_SANKAKU_THROW_WITH_A_HIGHER_RISK = (
        RefereeingRule.KATA_SANKAKU_THROW_WITH_A_HIGHER_RISK,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    A kata-sankaku throw in tachi-waza with a higher risk of injury.
    """
    KATA_SANKAKU_BLOCKING_WITH_BOTH_LEGS = (
        RefereeingRule.KATA_SANKAKU_BLOCKING_WITH_BOTH_LEGS,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Kata-sankaku in ne-waza blocking the opponent's body with both legs.
    """
    USHIRO_SANKAKU_WITH_A_HIGHER_RISK = (
        RefereeingRule.USHIRO_SANKAKU_WITH_A_HIGHER_RISK,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Ushiro-sankaku in ne-waza with a higher risk of injury.
    """
    FALLING_BACKWARDS_WITH_THE_OPPONENT_ON_THE_BACK = (
        RefereeingRule.FALLING_BACKWARDS_WITH_THE_OPPONENT_ON_THE_BACK,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Falling backwards intentionally with the opponent clinging to the back.
    """
    LIFTING_AND_PUSHING_DOWN = (
        RefereeingRule.LIFTING_AND_PUSHING_DOWN,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Lifting the opponent and pushing them back onto the tatami without a technique.
    """
    DISREGARDING_THE_REFEREE = (
        RefereeingRule.DISREGARDING_THE_REFEREE,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Disregarding the referee's instructions.
    """
    DEROGATORY_CALLS_OR_GESTURES = (
        RefereeingRule.DEROGATORY_CALLS_OR_GESTURES,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Derogatory calls, remarks or gestures.
    """
    HARD_OR_METALLIC_OBJECT = (
        RefereeingRule.HARD_OR_METALLIC_OBJECT,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Wearing a hard or metallic object.
    """
    ACTION_AGAINST_THE_SPIRIT_OF_JUDO = (
        RefereeingRule.ACTION_AGAINST_THE_SPIRIT_OF_JUDO,
        PenaltyGroup.ACT_AGAINST_THE_SPIRIT_OF_JUDO,
    )
    """
    Any other action against the spirit of judo.
    """
