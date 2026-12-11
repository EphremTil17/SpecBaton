---
skill: conduct
target: skills/conduct/SKILL.md, section 8 "Rounds"
kind: add
status: accepted
filed: 2026-12-10
filed-by: claude-opus-5-5
skill-version: 0.8.0
---

# A long package commits after each finished task, so interrupted work survives

## Friction

A delegated implementation can be stopped mid-package by a usage limit or a session restart. Work
left uncommitted then survives only as one diff in a worktree, and the successor (a new agent or the
orchestrator) has to work out from that diff which tasks are finished, half done or not started; the
follow-up brief can only say "partial work".

## Evidence

- **Instances:** 2, across 2 implementation packages
- **Projects:** one
- **Cost each time:** a full extra reading pass by the successor to sort the diff into tasks before it
  could continue, and a follow-up brief that could not say what was left.
- **One example,** rewritten so it could be any project: an implementer stopped by a usage limit after
  finishing most of its tasks left one uncommitted diff across about ten files. The next agent spent
  its first pass deciding which hunks belonged to which task before it could resume the remaining
  ones.

## Why this is the skill's

Conduct has no default about how delegated work is checkpointed, and `handoff`'s
`references/implementing.md` asks for a commit at the end of a round, which is exactly what an
interruption prevents. Considered elsewhere: the project's standing implementer rules (the
orchestrator added it there after the second instance and it helped, but every project would learn it
again) and the machine's setup file (it is not about a machine). Interruptions are a property of
running agents, not of any project.

## Proposed change

**Replaces:**

> nothing: a new line after "- Send follow-ups to the agent that already has the context while it is
> useful; start a fresh one when its context is mostly noise."

**With:**

> - **Ask long packages to commit after each finished task.** An agent can be stopped mid-package by a
>   limit or a restart; its commit log then tells the successor what is done, instead of a diff it
>   must take apart.

## What it costs

One bullet. More commits per package; projects that squash before release fold them anyway, and the
commits land on the agent's own branch, not a shared one. It can misfire if an agent commits a
half-finished task as done; the wording says finished task. It is not worth asking for in short
packages of a handful of tool calls.

## How we will know

After an interruption, the follow-up brief names the finished tasks from the commit log, and no
"re-derived the state from the diff" friction appears. If interrupted work is still lost, the loss is
inside a task, and the fix is smaller tasks, not this line.

## Seen again

## Decision

Accepted in v0.9.0, close to the proposed wording, in section 8: "Have a long implementation
commit after each finished task, on its own branch."

The same gap existed in `handoff`, where a round can stop when the implementer's quota runs out:
`references/implementing.md` and item 7 of the spec template's implementer contract now ask for a
commit as each part of the work is finished, not only at the end.
