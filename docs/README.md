# SpecBaton documentation

Documentation about the repository itself: how it is versioned and what changed between
releases.

The skill's own instructions are not here. Agents load them from the skill folder, so they stay
in `skills/handoff/`:

- `SKILL.md`: entry point, roles, lifecycle, commands and rules;
- `references/`: the orchestrator's playbook and the guides for writing specs, dispatching,
  implementing and reviewing;
- `resources/`: the templates;
- `lessons/`: the domain-level lessons and the per-model profiles.

## Contents

| Path | What it holds |
| :-- | :-- |
| [`changelog/`](changelog/README.md) | one file per release, newest listed first in its index |
| [`versioning.md`](versioning.md) | the version scheme and the steps to cut a release |
