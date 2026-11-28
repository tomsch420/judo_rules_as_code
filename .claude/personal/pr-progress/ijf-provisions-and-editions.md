## Plan
- Rule enum, editions, publications and dated parameters for 2025-2028 (done in 9721e84).
- Follow-ups: the 2025 version's text and the 21.01.2026 version's application date, which decide the values before 2026-01-21.

## Done
- 9721e84: RefereeingRule (Art. 6.1, 7 a-c, 18.1), DatedParameter.value_on, RefereeingParameter, ORM round trip; generator skips exceptions and enum value classes; QUOTE_THE_RULEBOOK_VERBATIM.
- Owner decided: wording verbatim; valid_from = 2026-01-21.
- 18 tests pass against cram2/main @ 2c89f08 at 76e382d; krrood check clean.
- Review: article is an ArticleNumber of levels (76e382d), replied on the thread.

## Next
- CI on PR #4, then owner review of the draft.
