# Project knowledge base

Facts about this project that a capable agent could still miss while investigating, and that
earlier handoffs needed. `brief` tells every implementer, auditor and reviewer to read this
file first. It lives with the project, in `.agents/`, never with the skill.

Implementers add facts here themselves; auditors propose them in their report. Every change
made during a round is listed for review (`handoff.py check`).

What belongs here, and what does not:

- **Here:** how this project's commands, deploys, tests, runtime and dependencies actually
  behave, especially where they surprise. One fact per bullet, with a `file:line` or a command
  that shows it, and the handoff that learned it, e.g. `(0007)`.
- **Not here:** how a model tends to behave. That is a lesson: it goes to `.agents/lessons/`
  with `handoff.py lesson add`, written so it would apply to any project in its domain.
- **Never:** secrets, tokens, credentials, real IP addresses or personal data. Describe where
  a secret lives, never its value.

Keep it current: when a fact stops being true, fix or delete it in the change that made it
false. The spec wins over this file when they disagree.

## Commands and deploys

## Tests and verification

## Runtime and dependencies

## Live system and off-limits
