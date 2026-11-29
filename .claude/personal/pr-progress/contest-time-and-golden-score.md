## Plan
- PR #8 (draft): rules of Art. 8.4, 13, 19, 20; Withdrawal event + WithdrawalReason; ContestTimeline.age_category; ContestOutcome via ContestTimeline.outcome (withdrawal, hansoku-make, ippon, end of regular time, golden score).

## Done
- a7a19d4: everything in the plan; 99 tests pass locally (tests/contest, tests/rulebook, top level); krrood check clean (needs PYTHONPATH=src to import enum mixins); AGENTS.md unchanged; 23 new wordings checked against the rulebook text.
- Decided: waza-ari count, then yuko count, decides unequal scores (Art. 15 counting sentence) - for the owner to confirm; first deciding announcement ends the contest; simultaneous decisions raise.

## Next
- CI on a7a19d4; owner review of the draft PR #8, above all the unequal-scores reading.
