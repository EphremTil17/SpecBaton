---
skill: <conduct | handoff>
target: <file and section, e.g. skills/conduct/SKILL.md, section 7 "Briefs">
kind: <sharpen | add | remove | lesson>
status: open
filed: <YYYY-MM-DD>
filed-by: <the orchestrating model, e.g. claude-opus-5-5, or your name>
skill-version: <the release in use, from `handoff.py --version`>
---

# <The pattern in one line, as a rule: "A brief separates what is verified from what is assumed">

## Friction

<!-- What goes wrong, stated for its whole kind of work (investigate, implement, review, panel,
brief) and domain, so that it holds in a project nobody here has seen. Two or three sentences. -->

## Evidence

<!-- Counts, not stories. No project names, paths or hostnames. -->

- **Instances:** <how many, across how many separate tasks>
- **Projects:** <one | several>
- **Cost each time:** <a wasted round, lost work, a wrong result caught late, tokens or minutes>
- **One example,** rewritten so it could be any project:

## Why this is the skill's

<!-- Which default caused it, or which default is missing. Check both skills first, `handoff`'s
lessons included (`handoff.py lesson list`): the other one may already say it. If a default
already covers it, quote the line and say why it did not register. Say where else you
considered putting it (the project's knowledge.md, a model's profile, the setup file, your own
brief habits) and why it does not belong there. -->

## Proposed change

<!-- Exact wording, ready to paste. For kind `lesson`: the lesson's text, its domains, its
audience (implementers or orchestrators) and its counts so far. -->

**Replaces:**

> <the current text, quoted, or "nothing: a new line after …">

**With:**

> <the new text>

## What it costs

<!-- Lines added to the skill, when the new default should not apply, and how it could misfire
or be over-applied. "Nothing" is rarely true. -->

## How we will know

<!-- What should stop appearing in friction logs if this works, and what would show that it did
not help. -->

## Seen again

<!-- Later proposers add one line each instead of filing a duplicate:
- <YYYY-MM-DD> · <n> instances · <the same project | another project> · <what differed, if anything> -->

## Decision

<!-- The maintainer's: accepted in v<version> (and what changed from the proposed wording),
declined because …, or deferred until …. -->
