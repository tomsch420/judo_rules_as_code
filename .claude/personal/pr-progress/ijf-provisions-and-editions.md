## Plan
- Rulebook, RuleEdition (Olympic cycle), RulebookPublication (the cited document version) in `rulebook/`.
- InternationalJudoFederationRule: frozen-dataclass enum base; RefereeingRule members of the 2025-2028 edition quoted from the Sport and Organisation Rules version 21.01.2026.
- DatedValue / DatedParameter with value_on(day=...), mapped by ORMatic; refereeing parameters (contest durations, osaekomi times, shido for hansoku-make).
- Tests first: rule members, value_on, no value in force before the publication, ORM round trip.

## Done
- Bootstrap: branch, draft PR #4, item recorded in progress.

## Next
- Tests for the rule enum and dated parameters, then the code.
