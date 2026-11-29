"""
The rules for this repository only, which ``krrood agents-md`` writes into ``AGENTS.md``
after the rules krrood ships.
"""

from __future__ import annotations

from krrood.development_tools.agents.rule import Section

# %% rulebook


class RulebookRules(Section):
    """
    The rules on how a rule of the International Judo Federation stands in code and is
    traced to its source.
    """

    A_RULE_IS_AN_INTERNATIONAL_JUDO_FEDERATION_RULE_MEMBER = (
        "A rule of the International Judo Federation lives in code as a member of the "
        "`InternationalJudoFederationRule` enum (rulebook, edition, article, paragraph, "
        "title, wording); everything references the member, never a rulebook document or "
        "a link in a docstring"
    )

    EVERY_OUTCOME_NAMES_ITS_RULES = (
        "Every derived outcome (score, penalty, winner, placing, ranking points, "
        "qualification) names the `InternationalJudoFederationRule` members that decided it"
    )

    NEVER_GUESS_AN_AMBIGUOUS_RULE = (
        "Where the rulebook is ambiguous or silent, the reading stays a blocked plan item "
        "until a referee or the International Judo Federation's text settles it; the code never guesses"
    )

    AN_ESTIMATE_FROM_VIDEO_NAMES_ITS_GESTURE_AND_CONFIDENCE = (
        "What a video shows may be estimated, unlike a reading of the rulebook: an "
        "announcement detected from the referee names the Article 4 gesture member it "
        "matched and a confidence, and stays apart from the announcements a timeline is "
        "given"
    )


# %% abbreviations


class AbbreviationsRules(Section):
    """
    The rules on abbreviations, which krrood's naming rules forbid in identifiers.
    """

    NO_ABBREVIATION_ANYWHERE_IN_THE_CODE = (
        "No abbreviation anywhere in the code: identifiers, module and file names, "
        "docstrings, comments and rule wording. The International Judo Federation is named "
        "in full, never `IJF`; an object-relational mapping is never an `ORM`. Only a name a "
        "dependency gives stays as it is, such as `krrood.ormatic`, `sqlalchemy.orm` or "
        "`ormatic_interface.py`"
    )

    QUOTE_THE_RULEBOOK_VERBATIM = (
        "A quotation of a rulebook or another document, such as the `wording` and the "
        "publication title of an `InternationalJudoFederationRule` member, stays verbatim, "
        "abbreviations included"
    )


# %% dated parameters


class DatedParametersRules(Section):
    """
    The rules on values that change between rulebook editions.
    """

    A_CHANGING_VALUE_IS_A_DATED_PARAMETER = (
        "A value that differs between rulebook editions (contest duration, osaekomi times, "
        "shido limit, ranking points, categories) is a `DatedParameter` asked for its value "
        "on the contest date, never a fixed `init=False` constant"
    )


# %% contests


class ContestsRules(Section):
    """
    The rules on how a contest is recorded and what is derived from it.
    """

    A_CONTEST_IS_A_TIMELINE = (
        "A contest is a timeline of referee events; its scores, time, penalties and winner "
        "are derived from it, never stored and edited"
    )

    A_CORRECTION_IS_AN_EVENT = (
        "A correction, such as one after video review, is an event withdrawing or replacing "
        "an earlier one; the timeline keeps what the referee first gave"
    )


# %% exceptions


class ExceptionsRules(Section):
    """
    The rules on rules that override others.
    """

    DECLARE_AN_EXCEPTIONS_PRIORITY = (
        "An exception is declared with its priority over the rule it overrides, as direct "
        "hansoku-make over the shido count; precedence is never implied by call order"
    )


# %% conditions


class ConditionsRules(Section):
    """
    The rules on how a rule's condition is written.
    """

    WRITE_A_CONDITION_IN_THE_ENTITY_QUERY_LANGUAGE = (
        "A rule's condition is written in krrood's entity query language; a krrood "
        "`Predicate` only where the logic cannot be written in it, or where speed matters more than appearing in the inference "
        "explanation"
    )

    BORROW_IDEAS_NOT_DEPENDENCIES = (
        "Borrow the ideas of Catala (exceptions with priority), OpenFisca (dated "
        "parameters) and LegalRuleML (provision traceability); adopt none of them as a "
        "dependency"
    )


# %% tests


class TestsRules(Section):
    """
    The rules on what the tests read.
    """

    TESTS_READ_REAL_CONTESTS = (
        "Tests read real contests; the rule wording is the "
        "`InternationalJudoFederationRule` enum's, and the International Judo Federation's "
        "rulebook documents are never committed, only cited as each member's source"
    )


# %% generated files


class GeneratedFilesRules(Section):
    """
    The rules on the files a program writes.
    """

    NEVER_TRACK_WHAT_A_PROGRAM_WRITES = (
        "Nothing a program writes is tracked, and the continuous integration fails if `ormatic_interface.py` is "
        "committed. The exception is `AGENTS.md`, read by agents from the checkout; a test "
        "fails when it is not what `krrood agents-md` generates. Never edit it: change a "
        "rule in `agent_rules.py` and regenerate it"
    )

    BUILD_THE_OBJECT_RELATIONAL_MAPPING = (
        "Build the object-relational mapping with "
        "`python scripts/generate_object_relational_mapping.py`, or let the test "
        "session do it: `tests/conftest.py` runs that script before any test imports it"
    )
