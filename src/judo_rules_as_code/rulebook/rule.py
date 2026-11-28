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
    The paragraph's number or letter as the rulebook writes it; where the article prints
    a sub-heading instead, that sub-heading with the letter below it, such as ``Ippon
    evaluation in ne-waza a)``; where it prints neither, the paragraph's position in the
    article; ``None`` for the whole article.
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
