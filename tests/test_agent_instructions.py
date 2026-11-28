"""
The instructions coding agents read in this repository, generated from its rules.
"""

from __future__ import annotations

from pathlib import Path

from krrood.development_tools.agents.instructions import AgentsInstructions

# %% generated instructions


def repository_root() -> Path:
    """
    :return: The directory of this checkout, which holds ``AGENTS.md``.
    """
    return Path(__file__).resolve().parents[1]


def test_agents_md_is_what_the_rules_generate():
    """
    ``AGENTS.md`` was regenerated with the last change to a rule and not edited by hand.
    """
    instructions = AgentsInstructions.from_repository(repository_root=repository_root())

    assert instructions.path.read_text(encoding="utf-8") == instructions.text


def test_agents_md_holds_this_repositorys_rules():
    """
    ``krrood agents-md`` found ``agent_rules.py``, so its rules follow krrood's.
    """
    text = (repository_root() / "AGENTS.md").read_text(encoding="utf-8")

    assert "from IjfRulesRules in agent_rules.py" in text


def test_claude_md_points_claude_at_agents_md():
    """
    Claude Code reads ``CLAUDE.md``, which takes the rules in by including
    ``AGENTS.md``.
    """
    claude_instructions = repository_root() / "CLAUDE.md"

    assert claude_instructions.read_text(encoding="utf-8").startswith("@AGENTS.md\n")
