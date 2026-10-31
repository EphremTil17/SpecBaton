# SpecBaton: notes for agents working on this repository

- This repository is the live `handoff` skill: `~/.agents/skills/handoff` links to
  `skills/handoff/`, so every edit takes effect for every agent immediately. Keep the CLI working
  at every commit.
- `skills/handoff/scripts/handoff.py` uses only the Python standard library and must keep running
  on Python 3.10. Lint before committing: `ruff format --check`, `ruff check`, `pyright` (all
  configured in `pyproject.toml`).
- `skills/handoff/lessons/` is accumulated data, not code. Add lessons with
  `handoff.py lesson add|seen`; edit by hand only to merge, reword or retire them, and keep each
  section to about 25 lessons.
- Instructions are written for the agent that reads them: the orchestrator files
  (`orchestrating.md`, `writing-specs.md`, `reviewing.md`, `dispatch.md`) assume Claude Opus
  orchestrating; `implementing.md` and the templates must work for any implementing agent.
- No secrets, tokens or personal data in templates, lessons or examples.
