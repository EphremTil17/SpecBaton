# SpecBaton: notes for agents working on this repository

- This repository holds two skills, `skills/handoff/` and `skills/conduct/`. A linked install
  (`~/.agents/skills/<name>` pointing here) makes every edit live for every agent immediately.
  Keep the CLI working at every commit.
- `conduct` is the one place written for agents with a native subagent tool; it may name Claude
  Code's tools as the concrete example, but still names no model as a default (tiers map to
  models in the setup file's `## Conduct` section). Keep it short: principles and defaults, not
  procedures.
- `skills/handoff/scripts/handoff.py` uses only the Python standard library and must keep running
  on Python 3.10. Lint before committing: `ruff format --check`, `ruff check`, `pyright` (all
  configured in `pyproject.toml`).
- `skills/handoff/lessons/` is accumulated data, not code, and the CLI never writes it:
  `lesson add|seen` record into each project's `.agents/lessons/`. Lessons reach this folder
  only by promotion, through a proposal the maintainer accepts. Edit it by hand to promote,
  merge, reword or retire lessons, and keep each section to about 25.
- A change to either skill from the projects that use them arrives as a proposal: one file in
  `proposals/`, from `proposals/TEMPLATE.md`, sent as a pull request or, on the maintainer's
  machine, written into this checkout. Proposers never edit a skill. A session working in this
  repository is the maintainer's: it reads open proposals here and in `gh pr list`, checks each
  for project identifiers, and with the owner's go decides it as `proposals/README.md` says,
  makes an accepted change itself and writes the decision into the file. The skills name this
  repository's public URL and no local path; a machine's own path belongs in its setup file.
- Never check out another branch in this working tree while installs link to it: every agent on
  the machine would run that branch. Use a separate worktree for anything unreleased.
- Instructions are written for the agent that reads them: the orchestrator files
  (`orchestrating.md`, `writing-specs.md`, `reviewing.md`, `dispatch.md`) assume a strong model
  orchestrating; `implementing.md` and the templates must work for any implementing agent.
- The skill names no model, platform or person as a default. Which models play each role, how
  briefs are dispatched and the owner's preferences belong in each machine's setup file
  (`handoff.py setup`, template `resources/setup.md`). How a platform behaves goes in
  `dispatch.md`; how a model behaves goes in its lessons and Profile.
- No secrets, tokens or personal data in templates, lessons or examples.
- The skill is project-agnostic: nothing in it may identify a project that used it. No project
  names, components, paths, hostnames or handoff numbers in lessons, model profiles, examples or
  guides; facts about one project live in that project. Before committing, grep the tree for the
  names of the projects the lessons came from.
- Every release is one commit plus an annotated tag `v<version>`, with a changelog file in
  `docs/changelog/`. Keep the version equal in `pyproject.toml`, in `__version__` in
  `handoff.py` and in the tag; `docs/versioning.md` says which number a change bumps.
- Documentation about the repository goes in `docs/`; instructions agents load stay in each
  skill's folder under `skills/`, because the skills are used from there.
