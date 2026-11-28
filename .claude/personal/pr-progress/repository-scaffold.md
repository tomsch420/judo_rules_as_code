## Plan
- Tests first: AGENTS.md matches `krrood agents-md`, CLAUDE.md includes it, the generated ORM interface imports.
- pyproject, package skeleton, agent_rules.py, AGENTS.md, CLAUDE.md, pre-commit.
- scripts/generate_orm.py run by tests/conftest.py; interface gitignored.
- CI: install action from cram2/main, whole suite, generated-files-untracked job.

## Done
- Branch and draft PR #3 opened; item recorded in progress.

## Next
- Local venv with krrood from the local cram2 checkout; write the tests.
