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
    The paragraph's number or letter as the rulebook writes it, a point as it cites one
    (``point 7 a)``), or a sub-heading with its letter (``Ippon evaluation in ne-waza
    a)``); where it prints none, the paragraph's position in the article; ``None`` for
    the whole article.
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

    GESTURES_ARE_HELD_THREE_TO_FIVE_SECONDS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "1",
        "Gestures",
        "The referee shall make gestures as indicated below when taking the following "
        "actions. The gestures should be maintained for three (3) to five (5) seconds "
        "while moving to ensure that the score is clearly visible to the IJF Head "
        "Referee Director(s), IJF Referee Supervisor(s) and the timekeeper(s).",
    )
    """
    A gesture is held for three to five seconds, so the officials can see it.
    """
    IPPON_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Ippon",
        "Gestures",
        "Ippon (100 points marked as ippon on the scoreboard): the referee raises one "
        "arm high above the head with the palm of the hand facing forward.",
    )
    """
    Ippon is shown with one arm raised high above the head.
    """
    WAZA_ARI_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Waza-ari",
        "Gestures",
        "Waza-ari (10 points on the scoreboard): the referee raises one arm sideways "
        "to shoulder height with the palm of the hand facing downwards. The waza-ari "
        "gesture: • Should start with the arm across the chest, then sideways to the "
        "correct finishing position. However, care should be taken when turning to "
        "keep the athletes within view.",
    )
    """
    Waza-ari is shown with one arm raised sideways to shoulder height.
    """
    WAZA_ARI_AWASETE_IPPON_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Waza-ari-awasete-ippon",
        "Gestures",
        "Waza-ari-awasete-ippon (two waza-ari score ippon, 100 points, marked as ippon "
        "on the scoreboard): first waza-ari, then the ippon gesture.",
    )
    """
    A second waza-ari is shown with the waza-ari gesture, then the ippon gesture.
    """
    YUKO_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Yuko",
        "Gestures",
        "Yuko (1 point on the scoreboard): the referee raises one arm sideways with "
        "the palm of the hand facing downwards, 45 degrees from his body. The yuko "
        "gesture: • Should start with the arm across the chest, then sideways to the "
        "correct finishing position.",
    )
    """
    Yuko is shown with one arm raised sideways, 45 degrees from the body.
    """
    OSAEKOMI_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Osaekomi!",
        "Gestures",
        "Osaekomi! (Hold is on!): while bending his body towards the athletes, shall "
        "point his arm, with the palm of the hand facing downwards. The referee must "
        "check that the timekeeper has started the timer before stopping the gesture "
        "and returning to a normal position to control the contest.",
    )
    """
    Osaekomi is shown by bending towards the athletes and pointing an arm at them.
    """
    TOKETA_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Toketa!",
        "Gestures",
        "Toketa! (Hold broken!): while bending his body towards the athletes, shall "
        "raise one of his arms, with the fingers of the hand straight and forward and "
        "the thumb up, to the front and quickly wave it from right to left two or "
        "three times. He must check the timekeepers correctly stop the time.",
    )
    """
    Toketa is shown by bending towards the athletes and waving a raised arm.
    """
    MATE_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Mate!",
        "Gestures",
        "Mate! (Wait!): shall raise one of his arms to shoulder height approximately "
        "parallel to the tatami and display the flattened palm of his hand (fingers "
        "up) to the timing and scoring technical officials.",
    )
    """
    Mate is shown with one arm raised to shoulder height, the palm towards the
    officials.
    """
    SONO_MAMA_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Sono-mama!",
        "Gestures",
        "Sono-mama! (Hold position!): shall bend forward and touch both athletes with "
        "the palms of his hands.",
    )
    """
    Sono-mama is shown by bending forward and touching both athletes.
    """
    YOSHI_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Yoshi!",
        "Gestures",
        "Yoshi! (Continue! or Resume!): shall firmly touch both athletes with the "
        "palms of his hands and bring pressure on them.",
    )
    """
    Yoshi is shown by pressing on both athletes with the palms.
    """
    STAND_UP_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Stand up",
        "Gestures",
        "Stand up (return to the contest start position): both arms extended towards "
        "the judoka concerned, palms upwards parallel to the tatami, the referee will "
        "move them two / three times from bottom to top with a movement of a few "
        "centimetres. The referee must ensure that the judoka sees the gesture "
        "clearly.",
    )
    """
    The athletes are told to stand up with both arms extended, palms up, moved upwards.
    """
    CANCELLATION_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "To cancel expressed opinion",
        "Gestures",
        "To cancel expressed opinion: to indicate the cancellation of an expressed "
        "opinion: shall repeat with one hand the same gesture while raising the other "
        "hand above the head to the front and wave it from right to left two or three "
        "times. There should be no announcement made when cancelling an expressed "
        "opinion (score or penalty).",
    )
    """
    An opinion is cancelled by repeating its gesture while waving the other hand above
    the head.
    """
    NOT_VALID_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Not valid",
        "Gestures",
        "Not valid (throwing action without scoring for both athletes): raising one "
        "hand above the head with the palm parallel to the head and wave it from right "
        "to left two or three times. No announcements are to be made.",
    )
    """
    A throw that scores for neither athlete is shown by waving one hand above the head.
    """
    KACHI_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Kachi",
        "Gestures",
        "Kachi: to indicate the winner, the referee and the athletes shall return to "
        "their positions at start of the contest; the referee take one step forward, "
        "first the left then the right, indicate the winner raising one hand, palm in, "
        "above shoulder height towards the winner; then take one step back, first the "
        "right then the left, to return to the contest start position.",
    )
    """
    The winner is shown with one hand raised above shoulder height towards them.
    """
    CALLING_THE_DOCTOR_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "To call the doctor",
        "Gestures",
        "To call the doctor: shall face the medical table, wave an arm (palm upwards) "
        "from the direction of medical table towards the injured athlete.",
    )
    """
    The doctor is called by waving an arm from the medical table towards the injured
    athlete.
    """
    PENALTY_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Shido or hansoku-make",
        "Gestures",
        "Shido or hansoku-make: shall point towards the athlete to be penalised with "
        "the forefinger extended from a closed fist.",
    )
    """
    A shido or hansoku-make is shown by pointing the forefinger at the athlete
    penalised.
    """
    NON_COMBATIVITY_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Non-combativity",
        "Gestures",
        "Non-combativity: shall rotate, with a forward motion, the forearms at chest "
        "height then point with the forefinger at the athlete to be penalised.",
    )
    """
    Non-combativity is shown by rotating the forearms at chest height, then pointing at
    the athlete.
    """
    FALSE_ATTACK_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "False attack",
        "Gestures",
        "False attack: shall extend both arms forward, with hands closed and then make "
        "a downward action with both hands",
    )
    """
    A false attack is shown with both closed hands extended forward, then moved down.
    """
    FIX_JUDOGI_GESTURE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(4,)),
        "Fix judogi",
        "Gestures",
        "Fix judogi: to direct the athlete(s) to re-adjust the judogi or hair: shall "
        "cross left hand over right, palms facing inwards, at belt height or put his "
        "hand, with little finger next to his hair, to show to athlete to fix his "
        "hair.",
    )
    """
    An athlete is told to fix the judogi with the hands crossed at belt height, or the
    hair with a hand by the hair.
    """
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
    OSAEKOMI_EXTENDS_REGULAR_TIME = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(8,)),
        "4",
        "Technique Coinciding with the Time Signal",
        "If Osaekomi! started in regular time (not in golden score) and the remaining "
        "time is insufficient to allow for the completion of the Osaekomi!, the time "
        "allotted for the contest shall be extended until either ippon (or equivalence "
        "yuko or waza-ari) is announced or the referee announces Sore-made!, or to "
        "allow until Toketa! and the referee announces Sore-Made!. During that time the "
        "athlete who receives the Osaekomi! (uke) can counterattack by applying "
        "shime-waza or kansetsu-waza. The time will continue until the announcement of "
        "ippon (or equivalence), or Sore-made!.",
    )
    """
    A hold running when regular time expires extends the contest until it scores or
    ends.
    """
    APPLICATION_OF_MATE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(11,)),
        "1",
        "Application of Mate",
        "The referee shall announce “Mate!” (Wait!) to stop the contest temporarily in "
        "the situations covered by this article. To recommence the contest, the "
        "referee shall announce “Hajime!” (Begin!). The athletes must quickly return "
        "after mate to their starting positions in the following cases: • The referee "
        "will give shido for stepping outside. • The referee will give a third (3rd) "
        "shido - hansoku-make. • The referee will ask the athletes to adjust their "
        "judogi. • The referee will ask the athletes to adjust their hair. • The "
        "referee is of the opinion that an athlete(s) requires medical attention. • "
        "The referee is of the opinion that there is a risk of danger to the athletes. "
        "The referee having announced “Mate!”, must take care to maintain the athletes "
        "within his view in case they did not hear the announcement and continue "
        "fighting or if any other incident arises.",
    )
    """
    Mate stops the contest until Hajime recommences it.
    """
    SONO_MAMA_STOPS_THE_CONTEST = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(12,)),
        "2",
        "Sono-mama",
        "In any case where the referee wishes to temporarily stop the contest without "
        "causing a change in their positions, he shall announce “Sono-mama!”, making "
        "the gesture under Article 4.7 while he must ensure that there is no change in "
        "the position or grip of either athlete.",
    )
    """
    Sono-mama stops the contest with the athletes held in their positions.
    """
    YOSHI_RECOMMENCES_THE_CONTEST = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(12,)),
        "3",
        "Sono-mama",
        "To recommence the contest, the referee shall announce “Yoshi!” (Continue!) "
        "making the gesture under Article 4.",
    )
    """
    Yoshi recommences a contest stopped by Sono-mama.
    """
    END_OF_THE_CONTEST = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "1",
        "End of the Contest",
        "In regular time (4 minutes), a contest can be won by: • A technical score or "
        "scores (yuko, waza-ari or ippon) • Direct hansoku-make • Indirect "
        "hansoku-make • Fusen-gachi • Kiken-gachi A penalty never corresponds to a "
        "score. The referee shall announce “Sore-made!” (Finished!) to indicate the "
        "end of contest in the cases covered in this article. After this announcement "
        "the referee shall always keep the athletes within his view in case, they do "
        "not hear his announcement and continue fighting. The referee shall direct the "
        "athletes to adjust their judogi, if necessary, prior to indicating the "
        "result. After the referee has indicated the result of the contest making the "
        "gesture under Article 4, the athletes shall take one step backwards, make the "
        "bow and leave the contest area by the sides of the mat, particularly around "
        "the safety area. When the athletes are leaving the mat, they must be wearing "
        "their judogi in the proper way and must not remove any part of the judogi or "
        "the belt before leaving the field of play. Should the referee award the "
        "victory to the wrong athlete in error, the IJF Head Referee Director(s) "
        "and/or IJF Referee Supervisor(s) must ensure that he changes this erroneous "
        "decision before the referee leaves the competition area. All actions and "
        "decisions taken by the referee and agreed by the IJF Head Referee "
        "Director(s) and/or IJF Referee Supervisor(s) shall be final and without "
        "appeal. The IJF Head Referee Director(s) and/or IJF Referee Supervisor(s) are "
        "responsible for all rules and decisions during the contest. In exceptional "
        "circumstances the decision will be made by the IJF Head Referee Director(s) "
        "and the IJF Ad Hoc Commission. The IJF Ad Hoc should be composed of one (1) "
        "representative from Refereeing, one (1) from Sport and one (1) from Education "
        "and Coaching. If possible, composition of the Ad Hoc Commission should "
        "include one (1) IJF elected official.",
    )
    """
    Sore-made ends the contest.
    """
    SORE_MADE_AT_IPPON = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "2 a)",
        "End of the Contest",
        "When one athlete scores ippon or waza-ari-awasete-ippon (Articles 15 and 16).",
    )
    """
    Ippon ends the contest.
    """
    SORE_MADE_AT_HANSOKU_MAKE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "2 b)",
        "End of the Contest",
        "In the case of hansoku-make (Article 18).",
    )
    """
    Hansoku-make ends the contest.
    """
    SORE_MADE_AT_KIKEN_GACHI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "2 c)",
        "End of the Contest",
        "In the case of kiken-gachi (Articles 19 and 20).",
    )
    """
    Kiken-gachi ends the contest.
    """
    SORE_MADE_AT_THE_END_OF_REGULAR_TIME = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "2 d)",
        "End of the Contest",
        "When the time allotted for the contest has expired.",
    )
    """
    The expiry of the contest's time ends it.
    """
    SORE_MADE_AT_A_SCORE_IN_GOLDEN_SCORE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "2 e)",
        "End of the Contest",
        "Yuko, waza-ari or ippon score in golden score.",
    )
    """
    Any technical score in golden score ends the contest.
    """
    WINNER_BY_IPPON = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "3 a)",
        "End of the Contest",
        "When one athlete has scored ippon or equivalent, he shall be declared the "
        "winner.",
    )
    """
    The athlete who scores ippon wins.
    """
    GOLDEN_SCORE_AFTER_EQUAL_SCORES = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "3 b)",
        "End of the Contest",
        "When both athletes have no technical score, or the technical scores are equal "
        "at the end of the regular contest time, the contest shall continue in golden "
        "score regardless of the number of shido given.",
    )
    """
    Equal technical scores at the end of regular time continue the contest in golden
    score, whatever the shido.
    """
    GOLDEN_SCORE_PERIOD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "4",
        "End of the Contest",
        "In individual and team competitions when contest time ends with the "
        "circumstances of paragraph 3b. of this article, the referee shall announce "
        "“Sore-made!” to end the contest temporarily and the athletes shall return to "
        "their starting positions. The referee shall announce “Hajime!” to restart the "
        "contest once the scoreboard is ready. There shall be no rest period between "
        "the end of the original contest and the start of golden score. There is no "
        "time limit for golden score. Any existing score(s) and/or numbers of shido "
        "from regular time are carried into the golden score period and will remain on "
        "the score board. Golden score can be won by a technical score (yuko, waza-ari "
        "or ippon), hansoku-make (direct or by accumulative shido) or kiken-gachi. If a "
        "direct hansoku-make is given, the consequences are the same as those in "
        "regular time. The referee will then announce “Sore-made!”.",
    )
    """
    Golden score has no time limit, carries the scores and shido of regular time over,
    and is won by a technical score, hansoku-make or kiken-gachi.
    """
    KIKEN_GACHI_FOR_DECLINING_GOLDEN_SCORE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "4 a)",
        "End of the Contest",
        "Should only one athlete exercise his right to participate in the “golden "
        "score” period, and the other athlete declines, the athlete who wishes to "
        "compete shall be declared the winner by “kiken-gachi”.",
    )
    """
    An athlete who declines golden score loses by kiken-gachi.
    """
    YUKO_FOR_OSAEKOMI_IN_GOLDEN_SCORE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(13,)),
        "4 d)",
        "End of the Contest",
        "“Osaekomi!” starting in golden score If “Osaekomi!” starts in golden score, "
        "after 5 seconds of osaekomi, tori will be awarded yuko, and the contest will "
        "end. The referee shall announce “Yuko! Sore-made!”.",
    )
    """
    A hold started in golden score scores yuko after five seconds and ends the contest.
    """
    IPPON_FOR_A_THROW = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(14,)),
        "1",
        "Ippon",
        "Ippon will be given when the athlete throws his opponent on the back, applying "
        "a technique or countering his opponent’s attacking technique, with "
        "considerable ability with maximum efficiency (*).",
    )
    """
    A throw on the back with speed, force and control scores ippon.
    """
    IPPON_FOR_A_HOLD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(14,)),
        "Ippon evaluation in ne-waza a)",
        "Ippon",
        "When an athlete holds with osaekomi-waza the other athlete, who is unable to "
        "get away for 20 seconds after the announcement of “Osaekomi!”.",
    )
    """
    A hold the held athlete cannot escape for the osaekomi time of ippon scores ippon.
    """
    IPPON_FOR_GIVING_UP = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(14,)),
        "Ippon evaluation in ne-waza b)",
        "Ippon",
        "When an athlete gives up by tapping twice (2) or more with his hand or foot or "
        "says “Maitta!” (I give up!) generally because of osaekomi-waza, shime-waza or "
        "kansetsu-waza.",
    )
    """
    The opponent of an athlete who gives up scores ippon.
    """
    IPPON_FOR_LOSS_OF_CONSCIOUSNESS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(14,)),
        "Ippon evaluation in ne-waza c)",
        "Ippon",
        "When an athlete loses consciousness due to osaekomi-waza, shime-waza or "
        "kansetsu-waza.",
    )
    """
    The opponent of an athlete who loses consciousness scores ippon.
    """
    WAZA_ARI_FOR_A_THROW = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(15,)),
        "Evaluation of the points in tachi-waza",
        "Waza-ari and Yuko",
        "The referee shall announce waza-ari (a near ippon) when in his opinion the "
        "applied technique corresponds to the following criteria: • Landing more than "
        "90 degrees of the shoulder axis but not on the back. • A score will be given "
        "for a whole side of the body landing even when the elbow is out. Only the "
        "shoulder position must be considered. Everything that is out of this range "
        "will be yuko or no score. • When the four ippon criteria (speed, force, on the "
        "back and skilfully controlled until the end of the landing) are not fully "
        "achieved.",
    )
    """
    A throw that lands beyond the side but not on the back, or misses an ippon
    criterion, scores waza-ari.
    """
    WAZA_ARI_FOR_A_HOLD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(15,)),
        "Waza-ari evaluation in ne-waza",
        "Waza-ari and Yuko",
        "When an athlete holds the other athlete with osaekomi-waza, after "
        "“Osaekomi!” for 10 seconds or more, but less than 20 seconds (10-19 seconds).",
    )
    """
    A hold between the osaekomi times of waza-ari and of ippon scores waza-ari.
    """
    YUKO_FOR_A_THROW = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(15,)),
        "YUKO",
        "Waza-ari and Yuko",
        "Yuko in tachi-waza is defined as: • Side landing (90 degrees) or more to the "
        "front landing. • Landing on upper back • Landing on the side on the shoulder "
        "axis and one elbow or one hand. • Landing on both buttocks, close to 90 "
        "degrees to the front, 90 degrees or more to the rear (yuko and no shido). • "
        "Landing on one buttock, with or without touching with elbow-elbows and/or "
        "arm-arms the mat. • Landing on the neck.",
    )
    """
    A throw that lands on the side, the upper back, a buttock or the neck scores yuko.
    """
    YUKO_FOR_A_HOLD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(15,)),
        "Yuko evaluation in ne-waza",
        "Waza-ari and Yuko",
        "When an athlete holds the other athlete with osaekomi-waza, after "
        "“Osaekomi!” is announced for 5 seconds or more, but less than 10 seconds (5-9 "
        "seconds).",
    )
    """
    A hold between the osaekomi times of yuko and of waza-ari scores yuko.
    """
    YUKO_SCORES_ARE_COUNTED = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(15,)),
        "Yuko evaluation in ne-waza",
        "Waza-ari and Yuko",
        "Yuko scores are counted (1, 2, 3, etc.) but they do not add up to waza-ari.",
    )
    """
    Yuko are counted, and no number of them makes a waza-ari.
    """
    WAZA_ARI_AWASETE_IPPON = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(16,)),
        None,
        "Waza-ari-awasete-ippon",
        "Should one athlete gain a second waza-ari in the contest, the referee shall "
        "announce waza-ari-awasete-ippon (two waza-ari score ippon).",
    )
    """
    A second waza-ari in the contest makes ippon.
    """
    OSAEKOMI_IS_ANNOUNCED_FOR_A_HELD_BACK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(17,)),
        "1",
        "Osaekomi-waza",
        "The referee shall announce “Osaekomi!” for applied Kodokan classified "
        "osaekomi-waza techniques or variants when the athlete being held: • Is "
        "controlled from the side, rear or on top by his opponent and • Has his full "
        "back or complete upper back (scapular region) in contact with the tatami.",
    )
    """
    Osaekomi is announced when the athlete held is controlled from the side, rear or on
    top and has the back or upper back on the tatami.
    """
    HOLDER_FREE_OF_THE_OPPONENTS_LEGS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(17,)),
        "2",
        "Osaekomi-waza",
        "The athlete applying the osaekomi-waza or variants must not have his body or "
        "his leg(s) controlled by his opponent’s legs either from above or from below "
        "the leg.",
    )
    """
    The athlete holding must not have the body or legs controlled by the opponent's
    legs.
    """
    HOLDER_ON_AND_OVER_THE_OPPONENT = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(17,)),
        "4",
        "Osaekomi-waza",
        "The athlete applying the osaekomi-waza must have his body on and over the "
        "opponent’s body covering it and holding the opponent down underneath his "
        "body.",
    )
    """
    The athlete holding covers the opponent with the body, holding them down underneath.
    """
    OSAEKOMI_TIME_CONTINUES = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(17,)),
        "6",
        "Osaekomi-waza",
        "Should an athlete who is controlling his opponent with an osaekomi-waza, "
        "change without losing control, into another osaekomi-waza, the “Osaekomi!” "
        "time will continue until the announcement of ippon (or equivalence), "
        "“Toketa!” or “Mate!”.",
    )
    """
    The osaekomi time runs until ippon, Toketa or Mate is announced.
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
    SHIDO_FOR_SLIGHT_INFRINGEMENTS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1)),
        "1",
        "Shido (Slight Infringements Group)",
        "During the contest an athlete can receive a shido for a lack of combativity, "
        "an illegal move or action that is not considered dangerous, untidy attire or "
        "hair.",
    )
    """
    A lack of combativity, an illegal move that is not dangerous, or untidy attire or
    hair is penalised with shido.
    """
    SLIGHT_INFRINGEMENT_EVALUATED_AS_HANSOKU_MAKE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1)),
        "6",
        "Shido (Slight Infringements Group)",
        "Shido infringements can be evaluated as hansoku-make if done in an obvious "
        "anti-sporting manner that is not fair play (e.g., if one athlete stamps on the"
        " foot of his opponent to throw him more than once, or just to block like "
        "crossing fingers to avoid the grip or uke, in an “Osaekomi!” situation, puts "
        "his hand forcefully on the face of tori to escape).",
    )
    """
    A slight infringement done in an obvious anti-sporting manner may be penalised with
    hansoku-make.
    """
    NEGATIVE_POSITION = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 1)),
        "point 1",
        "Shido for a Lack of Combativity",
        "Negative positions, against the fighting spirit, will be penalised by shido "
        "(to adopt in a standing position, after kumikata, an excessively defensive "
        "posture, not searching for an attack, a defensive attitude etc.).",
    )
    """
    An excessively defensive posture is penalised with shido.
    """
    FALSE_ATTACK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 1)),
        "point 2",
        "Shido for a Lack of Combativity",
        "To make an action designed to give the impression of an attack but which "
        "clearly shows that there was no intent to throw the opponent (false attack). "
        "False attacks are defined as: • Tori has no intention of throwing. • Tori "
        "attacks without kumikata or immediately releases the kumikata. • Tori makes a "
        "single fake attack or several repeated fake attacks with no breaking of uke’s "
        "balance. • Tori puts a leg in between uke’s legs to block the possibility of "
        "an attack. • Tori has no realistic possibility to throw.",
    )
    """
    An attack without the intent to throw is penalised with shido.
    """
    PULLING_DOWN_INTO_NE_WAZA = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 1)),
        "point 3",
        "Shido for a Lack of Combativity",
        "Unless in accordance with Article 10, to pull the opponent down to start "
        "ne-waza and the latter does not take advantage of this to continue into "
        "ne-waza, the referee shall announce “Mate!” and penalise with shido the "
        "athlete who has infringed Article 10.",
    )
    """
    Pulling the opponent down into ne-waza against Article 10 is penalised with shido.
    """
    NO_ATTACK_AFTER_KUMIKATA = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 1)),
        "point 4",
        "Shido for a Lack of Combativity",
        "In a standing position, after the referee announced “Hajime!” and after "
        "kumikata has been established, not to make any attacking moves. The time "
        "between conventional kumikata and making an attack is 45 seconds if there is a"
        " positive progression. The referees should penalise strictly the athlete who "
        "does not engage in conventional kumikata or who tries not to be gripped by the"
        " opponent.",
    )
    """
    Making no attack within 45 seconds of kumikata is penalised with shido.
    """
    GOING_OUTSIDE_THE_CONTEST_AREA = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 1)),
        "point 5",
        "Shido for a Lack of Combativity",
        "Without there being an attack engaged in a valid position (see Article 5 - "
        "Exceptions): • In tachi-waza to intentionally go outside the contest area; "
        "NOTE: in tachi-waza, the athletes are considered to be inside as long as white"
        " or blue has a minimum of one foot inside the contest area. • In ne-waza to go"
        " intentionally outside the contest area. NOTE: in ne-waza, the athletes are "
        "considered to be inside as long as white or blue has a part of the body inside"
        " the contest area. Exception: osaekomi-waza, shime-waza and kansetsu-waza "
        "where the action starts inside the contest area, from blue or white.",
    )
    """
    Going outside the contest area intentionally without an attack is penalised with
    shido.
    """
    HAND_OR_FOOT_ON_THE_FACE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 6",
        "Shido for an Illegal Move",
        "To put a hand, arm, foot, or leg directly on the opponent’s face. The face "
        "means the area within the line bordered by the forehead, the front of the ears"
        " and the jawline.",
    )
    """
    A hand, arm, foot or leg put directly on the opponent's face is penalised with
    shido.
    """
    AVOIDING_KUMIKATA = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 7",
        "Shido for an Illegal Move",
        "To intentionally avoid taking kumikata to prevent action in the contest. "
        "Normal kumikata is taking hold the right side of the opponent’s judogi, be it "
        "the sleeve, collar, chest area, top of the shoulder or back with the left hand"
        " and with the right hand the left side of the opponent’s judogi be it the "
        "sleeve, collar, chest area, top of the shoulder, or back and always above the "
        "belt or vice versa. To offer more chances to throw and more attractive judo, "
        "non-classical grips are allowed. Collar and lapel, one side, cross grip, belt "
        "grip, pocket and pistol grips are allowed when the attitude of the athlete is "
        "positive, when they are looking to perform positive attacks and throws. If "
        "taken, time will be allowed for the preparation of an attack. The same grip "
        "(or a collar and lapel grip) used to force the opponent with either one or "
        "both arms, to take a bending position, used in a defensive, negative, or "
        "blocking attitude, will be penalised by shido. See pictures 18.1-18.14.",
    )
    """
    Avoiding kumikata, or using a grip to bend the opponent defensively, is penalised
    with shido.
    """
    GRIPPING_THE_LEG_OR_BELOW_THE_BELT = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 8",
        "Shido for an Illegal Move",
        "All jacket grips and gripping under the belt to the level of the top of the "
        "inner thigh are allowed but shido will be given if using the jacket grip or "
        "under the belt to the level of the top of the inner thighs grip negatively. "
        "Hooking the legs with the hand or arm, leg grabbing, gripping the trousers and"
        " touching the leg from the top of the inner thigh down is forbidden and will "
        "be penalised with shido.",
    )
    """
    A negative jacket or below-the-belt grip, or a grip on the leg, is penalised with
    shido.
    """
    DUCKING_BENEATH_THE_ARM = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 9",
        "Shido for an Illegal Move",
        "Ducking beneath the opponent’s arm without an immediate attack will be "
        "penalised with shido.",
    )
    """
    Ducking beneath the opponent's arm without an immediate attack is penalised with
    shido.
    """
    HOOKING_A_LEG_BETWEEN_THE_LEGS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 10",
        "Shido for an Illegal Move",
        "Hooking one leg between the opponent’s legs unless immediately attacking with "
        "a throwing technique.",
    )
    """
    Hooking a leg between the opponent's legs without an immediate throw is penalised
    with shido.
    """
    HOLDING_THE_SLEEVE_END = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 11",
        "Shido for an Illegal Move",
        "In a standing position, to continually hold the opponent’s sleeve end(s) for a"
        " defensive purpose or to grasp by “screwing up” the sleeve end(s).",
    )
    """
    Holding or screwing up the opponent's sleeve end defensively is penalised with
    shido.
    """
    INTERLOCKING_THE_FINGERS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 12",
        "Shido for an Illegal Move",
        "In a standing position, to continually keep the opponent’s fingers of one or "
        "both hands interlocked, to prevent action in the contest or to take the wrist "
        "or the hands of the opponent only to avoid the grip or the attack on him.",
    )
    """
    Interlocking the opponent's fingers or taking their wrist to avoid the grip is
    penalised with shido.
    """
    GRIPPING_INSIDE_THE_TROUSER_LEG = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 13",
        "Shido for an Illegal Move",
        "Grips inside jacket and trousers In tachi-waza it is allowed to grip inside "
        "the sleeve as tori and as uke. In tachi-waza it is not allowed to grip inside "
        "the bottom of the trouser leg as tori and as uke, and will be penalised with "
        "shido. In ne-waza it is allowed to grip inside the sleeve as tori and as uke. "
        "In ne-waza it is allowed to grip inside the bottom of the trouser leg as tori "
        "and as uke.",
    )
    """
    Gripping inside the bottom of the trouser leg in tachi-waza is penalised with shido.
    """
    BENDING_BACK_A_FINGER = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 14",
        "Shido for an Illegal Move",
        "To bend back the opponent’s finger(s) to break his grip.",
    )
    """
    Bending back the opponent's finger to break the grip is penalised with shido.
    """
    BREAKING_THE_GRIP_WITH_TWO_HANDS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 15",
        "Shido for an Illegal Move",
        "a) Breaking the grips with one or two hands but keeping minimum one grip is "
        "allowed. b) Breaking grips with one hand and NOT keeping a grip is allowed. c)"
        " Breaking the grip with two hands but NOT keeping a grip is shido. d) For "
        "example, if the athlete in the blue judogi has one grip and the athlete in the"
        " white judogi decides to break with two hands, white should keep at least one "
        "grip in their hand. So, if blue has one grip, after breaking with two hands, "
        "white shall keep at least one grip. If after breaking the grip, white does not"
        " have any grip anymore, it is shido. See pictures 18.15-18.16.",
    )
    """
    Breaking the grip with two hands without keeping a grip is penalised with shido.
    """
    BREAKING_THE_GRIP_WITH_THE_KNEE_OR_LEG = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 16",
        "Shido for an Illegal Move",
        "To break the grip of the opponent with the knee or leg (pictures 18.26-18.27).",
    )
    """
    Breaking the grip with the knee or leg is penalised with shido.
    """
    COVERING_THE_LAPEL = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 17",
        "Shido for an Illegal Move",
        "Cover the upper part of the lapel of the judogi jacket to prevent the grip "
        "(picture 18.28).",
    )
    """
    Covering the upper lapel to prevent the grip is penalised with shido.
    """
    BLOCKING_THE_HAND = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 18",
        "Shido for an Illegal Move",
        "Blocking the opponent’s hand (pictures 18.29-18.30).",
    )
    """
    Blocking the opponent's hand is penalised with shido.
    """
    LEG_GRABBING = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 19",
        "Shido for an Illegal Move",
        "Leg grabbing, grabbing the trousers, blocking, or pushing the opponent’s "
        "leg(s) with their hands or arms. It is possible to grip the leg only when the "
        "two opponents are in a clear ne-waza position and the tachi-waza action has "
        "stopped. See pictures 18.31-18.36.",
    )
    """
    Grabbing, blocking or pushing the opponent's leg with the hands or arms is penalised
    with shido.
    """
    ENCIRCLING_WITH_THE_BELT_OR_JACKET = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 20",
        "Shido for an Illegal Move",
        "To encircle the end of the belt or jacket around any part of the opponent’s "
        "body. The act of “encircling” means that the belt or jacket must completely "
        "encircle. Using the belt or jacket as an anchor for a grip (without "
        "encircling), e.g., to trap the opponent’s arm, should not be penalised.",
    )
    """
    Encircling the opponent with the end of the belt or jacket is penalised with shido.
    """
    JUDOGI_IN_THE_MOUTH = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 21",
        "Shido for an Illegal Move",
        "To take the judogi in the mouth (either his own or his opponent’s judogi).",
    )
    """
    Taking the judogi in the mouth is penalised with shido.
    """
    FOOT_IN_THE_BELT_COLLAR_OR_LAPEL = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 22",
        "Shido for an Illegal Move",
        "To put a foot or a leg in the opponent’s belt, collar or lapel.",
    )
    """
    A foot or leg put in the opponent's belt, collar or lapel is penalised with shido.
    """
    SHIME_WAZA_WITH_THE_BELT_JACKET_OR_FINGERS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 23",
        "Shido for an Illegal Move",
        "To apply shime-waza using either your own or your opponent’s belt or bottom of"
        " the jacket or using only the fingers (picture 18.39).",
    )
    """
    Shime-waza with a belt, the bottom of the jacket or only the fingers is penalised
    with shido.
    """
    OVER_STRETCHING_THE_LEG = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 24",
        "Shido for an Illegal Move",
        "In osaekomi-waza, shime-waza or kansetsu-waza, over-stretching the leg is "
        "forbidden and the referee will announce mate immediately and sanction the "
        "athlete with shido (picture 18.40).",
    )
    """
    Over-stretching the leg in osaekomi-waza, shime-waza or kansetsu-waza is penalised
    with shido.
    """
    BEAR_HUG_WITH_CLASPED_HANDS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 25",
        "Shido for an Illegal Move",
        "Bear hug in tachi-waza if tori clasps both hands together to form a circle or "
        "if tori’s hand(s) clasp the opposite arm(s) to form a circle will be penalised"
        " with shido. Bear hug in tachi-waza is allowed if tori’s hands are not "
        "clasped. Bear hug where tori catches his own sleeve with his opposite hand is "
        "allowed. No shido will be given if tori makes bear hug with clasped hands in "
        "case tori has already a stable kumikata before or in case of transition from "
        "ne-waza to tachi-waza. These are valid grips for bear hug (pictures "
        "18.41-18.47).",
    )
    """
    A bear hug in tachi-waza with the hands clasped into a circle is penalised with
    shido.
    """
    LEGS_AROUND_THE_HEAD_IN_SHIME_WAZA = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 26",
        "Shido for an Illegal Move",
        "In shime-waza (ryote-jime with tori and uke face to face, hadaka-jime with "
        "tori on the back of uke or sankaku situation gripping the head with the legs "
        "just around the neck) using the legs to assist the grips around the opponent’s"
        " head without any arm of the opponent is “Mate!” and “Shido!”",
    )
    """
    Legs assisting a shime-waza around the head without the opponent's arm is penalised
    with shido.
    """
    KICKING_THE_HAND_ARM_OR_LEG = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 27",
        "Shido for an Illegal Move",
        "To kick with the knee or foot, the hand or arm of the opponent, in order to "
        "make him release his grip or to kick the opponent’s leg or ankle without "
        "applying any technique.",
    )
    """
    Kicking the opponent's hand, arm, leg or ankle without a technique is penalised with
    shido.
    """
    HITTING_THE_ARM = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 28",
        "Shido for an Illegal Move",
        "To hit clearly the arm of the opponent to break or avoid the grip.",
    )
    """
    Hitting the opponent's arm to break or avoid the grip is penalised with shido.
    """
    STANDING_ARMLOCK_OR_STRANGLE_WITH_A_LOWER_RISK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 29",
        "Shido for an Illegal Move",
        "Applying kansetsu-waza or shime-waza in tachi-waza without a judo throwing "
        "technique, or with a judo throwing technique with a lower risk of injury, "
        "where uke has the possibility to escape, performed with one or two hands on "
        "one arm will be penalised with shido. See also Article 18.2.2 point 3. See "
        "pictures 18.48-18.49.",
    )
    """
    Kansetsu-waza or shime-waza in tachi-waza with a lower risk of injury is penalised
    with shido.
    """
    ENTANGLING_THE_LEG = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 30",
        "Shido for an Illegal Move",
        "The act of entangling the leg without making an immediate attack must be "
        "penalised with shido (picture 18.50-18.57).",
    )
    """
    Entangling the leg without an immediate attack is penalised with shido.
    """
    KATA_SANKAKU_THROW_WITH_A_LOWER_RISK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 2)),
        "point 31",
        "Shido for an Illegal Move",
        "Applying kata-sankaku grip in tachi-waza with a throwing action, with or "
        "without “Mate!”, with a lower risk of injury will be penalised with shido. See"
        " also article 18.2.2 point 7 (picture 18.58).",
    )
    """
    A kata-sankaku throw in tachi-waza with a lower risk of injury is penalised with
    shido.
    """
    UNTIDY_JUDOGI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 3)),
        "point 32",
        "Shido for Untidy Attire or Hair",
        "If the judogi jacket, trousers and/or belt becomes undone during the contest "
        "the athlete is obliged to quickly fix it back to the correct position. This "
        "can be between Mate! and Hajime! or during any break in action. An athlete "
        "failing to do this will be given a penalty (shido or hansoku-make if it is the"
        " third penalty). A penalty will be given (shido or hansoku-make if it is the "
        "third penalty) to an athlete who unties their trousers and/or without "
        "permission from the referee. To intentionally disarrange his own or his "
        "opponent’s judogi; to untie or retie the belt or the trousers without the "
        "referee’s permission; to intentionally lose time arranging his judogi and "
        "belt. See pictures 18.59-18.60.",
    )
    """
    Leaving the judogi undone, or disarranging or retying it without permission, is
    penalised.
    """
    RETYING_THE_HAIR_AGAIN = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 3)),
        "point 33",
        "Shido for Untidy Attire or Hair",
        "Retying hair is allowed once per athlete per contest. Further occasions are "
        "penalised with shido (or hansoku-make if it is the third penalty).",
    )
    """
    Retying the hair more than once in a contest is penalised with shido.
    """
    CADET_THROWING_WITH_THE_HEAD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 4)),
        "point 34",
        "Penalties (Shido) in Cadet Competitions",
        "In cadet events athletes are not allowed to use the head to throw as TORI, "
        "they will be awarded shido.",
    )
    """
    A cadet using the head to throw is penalised with shido.
    """
    CADET_DEFENDING_WITH_THE_HEAD = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 4)),
        "point 35",
        "Penalties (Shido) in Cadet Competitions",
        "In cadet events athletes are not allowed to use the head to defend as UKE. In "
        "this situation, tori will be awarded a score, if any, and uke will be "
        "penalised with shido. See pictures 18.61-18.67.",
    )
    """
    A cadet using the head to defend is penalised with shido.
    """
    CADET_REVERSE_SEOI_NAGE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 4)),
        "point 36",
        "Penalties (Shido) in Cadet Competitions",
        "In cadet events there will be no score for reverse seoi-nage and TORI will be "
        "penalised with shido. The application of seoi-nage techniques when uke can "
        "perform ukemi and tori can control is allowed. In the variation of seoi-nage "
        "techniques when tori turns away from uke, twisting their tsurite and hikite "
        "using the same lapel of uke’s judogi, without controlling uke, standing or "
        "dropping down in an unknown direction, without giving the possibility to the "
        "opponent to perform ukemi and sometimes with uke falling with the neck on the "
        "mat, is forbidden. NOTE: Cadet athletes participating in senior or junior "
        "events must follow the relevant event age group rules (see Article 20).",
    )
    """
    A cadet's reverse seoi-nage is penalised with shido.
    """
    WASTING_TIME = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 1, 5)),
        "1",
        "Wasting Time",
        "Wasting the time between “Mate!” and “Hajime!” by not standing up after "
        "ne-waza action, by not returning immediately to starting position, by "
        "arranging too long the hair, by arranging too long the judogi, by tying too "
        "long the belt, or by a combination of these points, first time warning will be"
        " given, but second time and after that will be penalised with shido.",
    )
    """
    Wasting time between Mate and Hajime is penalised with shido from the second time
    on.
    """
    INDIRECT_OR_DIRECT_HANSOKU_MAKE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2)),
        "1",
        "Hansoku-make (Grave Infringements Group)",
        "Hansoku-make can be indirect from an accumulation of shido penalties (see "
        "Article 18.1) or direct which is an immediate disqualification. In either "
        "case, the opponent wins the contest by ippon.",
    )
    """
    Hansoku-make is indirect, by accumulated shido, or direct; either way the opponent
    wins by ippon.
    """
    HANSOKU_MAKE_FOR_DANGEROUS_TECHNIQUES = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 1)),
        "1",
        "Hansoku-make for Dangerous Techniques",
        "If this type of hansoku-make is awarded the athlete CAN continue in the "
        "competition.",
    )
    """
    An athlete given hansoku-make for a dangerous technique may continue in the
    competition.
    """
    HEAD_DIVING = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 1)),
        "point 1",
        "Hansoku-make for Dangerous Techniques",
        "To “dive”, onto the tatami by bending forward and downward while performing or"
        " attempting to perform techniques such as uchi-mata, harai-goshi, seoi-nage, "
        "tai-otoshi, kata-guruma, tsuri-goshi etc. it is forbidden to somersault "
        "forward when uke is on the shoulders or the back of tori. Tori can continue in"
        " the competition (see also Article 18.1.4 point 34).",
    )
    """
    Diving onto the tatami head first while throwing is penalised with hansoku-make.
    """
    HANSOKU_MAKE_AGAINST_THE_SPIRIT_OF_JUDO = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "1",
        "Hansoku-make for Acts against the Spirit of Judo",
        "If this type of hansoku-make is awarded the athlete CANNOT continue in the "
        "competition and will remain in the position they reached on the draw sheet (if"
        " this in the quarterfinal the position is 7th place). In a round robin any "
        "remaining contest(s) will be a win by ippon for the opponent.",
    )
    """
    An athlete given hansoku-make for an act against the spirit of judo may not continue
    in the competition.
    """
    KAWAZU_GAKE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 1",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To apply kawazu-gake (to throw the opponent by entangling one leg around the "
        "opponent’s leg, while facing more or less in the same direction as the "
        "opponent and falling backwards into him). Even if the thrower twists/turns "
        "during the throwing action, this should still be considered “kawazu-gake” and "
        "be penalised. Techniques such as o-soto-gari, o-uchi-gari, and uchi-mata where"
        " the foot/leg is entwined with opponent’s leg will be permitted and should be "
        "scored. See pictures 18.68-18.69.",
    )
    """
    Kawazu-gake is penalised with hansoku-make.
    """
    KANI_BASAMI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 2",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To apply kani-basami.",
    )
    """
    Kani-basami is penalised with hansoku-make.
    """
    DO_JIME = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 3",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To apply do-jime.",
    )
    """
    Do-jime is penalised with hansoku-make.
    """
    ASHI_GARAMI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 4",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To apply ashi-garami.",
    )
    """
    Ashi-garami is penalised with hansoku-make.
    """
    STANDING_ARMLOCK_OR_STRANGLE_WITH_A_HIGHER_RISK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 5",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Applying kansetsu-waza or shime-waza in tachi-waza without a judo throwing "
        "technique or with a judo throwing technique with a higher risk of injury, "
        "where uke has no possibility to escape, performed with one or two hands on one"
        " arm will be penalised with hansoku-make. See also Article 18.1.2 - Shido for "
        "an Illegal Move point 29.",
    )
    """
    Kansetsu-waza or shime-waza in tachi-waza with a higher risk of injury is penalised
    with hansoku-make.
    """
    REAPING_THE_STANDING_LEG_FROM_BEHIND = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 6",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Uke, when behind tori, cannot reap tori’s standing leg or legs from the "
        "inside.",
    )
    """
    Uke reaping tori's standing leg from the inside from behind is penalised with
    hansoku-make.
    """
    ENDANGERING_THE_OPPONENT = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 7 a)",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To make any action this may endanger or injure the opponent especially the "
        "opponent’s neck or spinal vertebrae.",
    )
    """
    An action that may endanger or injure the opponent's neck or spine is penalised with
    hansoku-make.
    """
    KATA_SANKAKU_THROW_WITH_A_HIGHER_RISK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 7 b)",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Applying kata-sankaku grip in tachi-waza with a throwing action, with or "
        "without “Mate!”, with a higher risk of injury of opponent’s neck or spinal "
        "vertebrae, will be considered hansoku-make. See also Article 18.1.2 point 31.",
    )
    """
    A kata-sankaku throw in tachi-waza with a higher risk of injury is penalised with
    hansoku-make.
    """
    KATA_SANKAKU_BLOCKING_WITH_BOTH_LEGS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 7 c)",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Kata-sankaku grip in ne-waza with blocking the opponent’s body with both legs "
        "is hansoku-make (picture 18.70).",
    )
    """
    Kata-sankaku in ne-waza blocking the opponent's body with both legs is penalised
    with hansoku-make.
    """
    USHIRO_SANKAKU_WITH_A_HIGHER_RISK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 7 d)",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Applying ushiro-sankaku grip in ne-waza action, with or without “Mate!”, with "
        "a with a higher risk of injury of opponent’s neck or spinal vertebrae, will be"
        " considered hansoku-make.",
    )
    """
    Ushiro-sankaku in ne-waza with a higher risk of injury is penalised with hansoku-
    make.
    """
    FALLING_BACKWARDS_WITH_THE_OPPONENT_ON_THE_BACK = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 8",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Intentionally fall backwards when the other athlete is clinging to his back "
        "and when either athlete has control of the other’s movement.",
    )
    """
    Falling backwards intentionally with the opponent clinging to the back is penalised
    with hansoku-make.
    """
    LIFTING_AND_PUSHING_DOWN = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 9",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To lift the opponent off the tatami and forcefully push him back onto the "
        "tatami without a judo technique.",
    )
    """
    Lifting the opponent and pushing them back onto the tatami without a technique is
    penalised with hansoku-make.
    """
    DISREGARDING_THE_REFEREE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 10",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To disregard the referee’s instructions.",
    )
    """
    Disregarding the referee's instructions is penalised with hansoku-make.
    """
    DEROGATORY_CALLS_OR_GESTURES = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 11",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To make unnecessary calls, remarks, or gestures derogatory to the opponent or "
        "referee during the contest.",
    )
    """
    Derogatory calls, remarks or gestures are penalised with hansoku-make.
    """
    HARD_OR_METALLIC_OBJECT = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 12",
        "Hansoku-make for Acts against the Spirit of Judo",
        "To wear or to have inside the judogi a hard or metallic object (covered or "
        "not).",
    )
    """
    Wearing a hard or metallic object is penalised with hansoku-make.
    """
    ACTION_AGAINST_THE_SPIRIT_OF_JUDO = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(18, 2, 2)),
        "point 13",
        "Hansoku-make for Acts against the Spirit of Judo",
        "Any action against the spirit of judo (this includes anything that can be "
        "described as anti-judo, for example being in the lead and, in the last seconds"
        " of the match, leaving the competition area to prevent the opponent from "
        "taking grips) may be punished by a direct hansoku-make at any time in the "
        "contest.",
    )
    """
    Any action against the spirit of judo may be penalised with direct hansoku-make.
    """
    FUSEN_GACHI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(19,)),
        "1",
        "Default and Withdrawal",
        "The decision of fusen-gachi (win by default) shall be given to any athlete "
        "whose opponent does not appear for his contest according to the 30 seconds "
        "rule.",
    )
    """
    An athlete whose opponent does not appear wins by fusen-gachi.
    """
    KIKEN_GACHI = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(19,)),
        "7",
        "Default and Withdrawal",
        "The decision of kiken-gachi shall be given to any athlete whose opponent "
        "withdraws from the competition for any reason, during the contest.",
    )
    """
    An athlete whose opponent withdraws during the contest wins by kiken-gachi.
    """
    REFUSAL_FOR_HYGIENE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(19,)),
        "8",
        "Default and Withdrawal",
        "Any athlete not willing to comply with the requirements of hygiene, hair and "
        "head cover regulation (see E1.3 Hygiene) shall be refused the right to compete "
        "and the opponent shall win the contest by fusen-gachi, if the contest has not "
        "yet started, or by kiken-gachi, if the contest has already started.",
    )
    """
    An athlete refused for hygiene, hair or head cover loses by fusen-gachi before the
    contest starts, by kiken-gachi after.
    """
    LOST_CONTACT_LENS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(19,)),
        "9",
        "Default and Withdrawal",
        "If an athlete loses a contact lens during the contest and cannot immediately "
        "recover it, and if he then informs the referee that he cannot continue "
        "competing without the contact lens, the referee shall give the victory to his "
        "opponent by kiken-gachi.",
    )
    """
    An athlete who cannot go on without a lost contact lens loses by kiken-gachi.
    """
    INJURY_CAUSED_BY_THE_INJURED_ATHLETE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "a) 1",
        "Injury, Illness or Accident",
        "Where the cause of the injury is attributed to the injured athlete, he shall "
        "lose the contest.",
    )
    """
    An athlete who caused their own injury loses.
    """
    INJURY_OF_UNDETERMINED_CAUSE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "a) 2",
        "Injury, Illness or Accident",
        "Where it is impossible to determine which of the athletes was the cause of the "
        "injury, the athlete unable to continue shall lose the contest.",
    )
    """
    An injured athlete unable to continue loses when the cause cannot be determined.
    """
    SICKNESS = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "b)",
        "Injury, Illness or Accident",
        "Sickness, generally, where one athlete is taken sick during a contest and is "
        "unable to continue, he shall lose the contest.",
    )
    """
    An athlete taken sick and unable to continue loses.
    """
    DOCTOR_ADVISES_THE_ATHLETE_CANNOT_CONTINUE = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "Medical Examinations a)",
        "Injury, Illness or Accident",
        "The referee shall call the doctor, if necessary, also inside the contest area, "
        "to attend to an athlete who has received a severe impact to the head or back "
        "(spinal column), or whenever the referee has reason to believe there may be a "
        "grave or serious injury. In either case, the doctor will examine the athlete "
        "in the shortest time possible and indicate to the referee whether the athlete "
        "can continue or not. Generally, only one (1) doctor for each athlete is "
        "allowed on the competition area. Should a doctor require any assistant(s), the "
        "referee must first be informed. The referee should remain near to the injured "
        "athlete to ensure that the assistance provided by the doctor is within the "
        "rules. The coach is never allowed on the competition area of the tatami. "
        "However, the referee may consult with the IJF Head Referee Director(s) and/or "
        "the IJF Referee Supervisor(s) and the IJF Medical Commissioner in case they "
        "need to comment on any decision. If the doctor, after examining an injured "
        "athlete, advises the referees that the athlete cannot continue the contest the "
        "referee, after consultation with the IJF Head Referee Director(s) and/or the "
        "IJF Referee Supervisor(s) and the IJF Medical Commissioner, shall end the "
        "contest and declare the opponent to be the winner by kiken-gachi.",
    )
    """
    An athlete the doctor finds unable to continue loses by kiken-gachi.
    """
    ATHLETE_ASKS_FOR_THE_DOCTOR = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "Medical Examinations b)",
        "Injury, Illness or Accident",
        "The athlete may ask the referee to call for the doctor, but in this case the "
        "contest is terminated, and his opponent shall win by kiken-gachi.",
    )
    """
    An athlete who asks for the doctor loses by kiken-gachi.
    """
    DOCTOR_ASKS_TO_ATTEND = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "Medical Examinations c)",
        "Injury, Illness or Accident",
        "The doctor may also ask to attend to his athlete, but in this case the contest "
        "is terminated, and the opponent will win by kiken-gachi.",
    )
    """
    An athlete whose doctor asks to attend to them loses by kiken-gachi.
    """
    THIRD_TREATMENT_OF_A_BLEEDING_INJURY = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "Bleeding injuries",
        "Injury, Illness or Accident",
        "Bleeding injuries, when a bleeding injury occurs, the referee shall call the "
        "doctor to assist in stopping and isolating the bleeding, outside the contest "
        "area, with the presence of another referee assigned to the specific tatami. "
        "The athlete is not allowed to compete while bleeding. The athlete is allowed "
        "to receive medical treatment of any type, such as minor bleeding or major "
        "bleeding, on two (2) occasions only. If an athlete needs treatment for a third "
        "(3rd) time, the referee shall declare the opponent the winner by kiken-gachi. "
        "However, in exceptional cases, the IJF AdHoc Commission, in consultation with "
        "the IJF Medical Commission, may allow the athlete to be treated a third (3rd) "
        "time.",
    )
    """
    An athlete who needs treatment of a bleeding injury a third time loses by kiken-
    gachi.
    """
    VOMITING = (
        RulebookPublication.SPORT_AND_ORGANISATION_RULES_21_JANUARY_2026,
        ArticleNumber(levels=(20,)),
        "Vomiting",
        "Injury, Illness or Accident",
        "Vomiting by an athlete shall result in kiken-gachi for the other athlete. (See "
        "paragraph: 4b) Sickness).",
    )
    """
    An athlete who vomits loses by kiken-gachi.
    """
