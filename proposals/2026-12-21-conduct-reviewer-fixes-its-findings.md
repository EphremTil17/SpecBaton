---
skill: conduct
target: skills/conduct/SKILL.md, section 8 "Rounds" (the follow-ups bullet)
kind: sharpen
status: open
filed: 2026-12-21
filed-by: claude-opus-5-5
skill-version: 0.9.1
---

# Findings go back to the reviewer that found them to be fixed, and the orchestrator reviews the fix

## Friction

When a review finds defects, the orchestrator opens fresh implementers for the fixes and writes them
a specification. The reviewer has already read the code, traced the cause and often has a failing
test and a tried fix, so the new agent spends most of its context rebuilding what another agent still
holds, and the orchestrator spends its own on a specification that repeats the review. The loop from
finding to fix gets slower and costs more, with no gain in quality: the reviewer usually runs at a
higher effort than the implementer that replaces it.

## Evidence

- **Instances:** 1 fix round: two fresh implementers after a review by four agents. Filed after one
  instance, at the user's request, because it was costly.
- **Projects:** one
- **Cost each time:** about 400,000 to 500,000 tokens of rebuilt context (the user's estimate), plus
  a long specification.
- **One example,** rewritten so it could be any project: a reviewer proved with a failing test that a
  retry loop never tried the last working address, and tried a fix that passed. The orchestrator
  wrote the finding into a specification and started a new agent, which had to read the same files
  before it could make the same change.

## Why this is the skill's

Section 8 already says "Send follow-ups to the agent that already has the context while it is
useful". It did not register because "follow-ups" reads as questions about a report, while the role
table separates reviewers ("no edits to the work") from implementers, so a fix looks like a new task
for a new role. Two of the four reviewers also had no copy of their own to edit, so they could not
have gone on to fix. Considered elsewhere: the project's knowledge file and the setup file, but this
is about how rounds are run in any project.

## Proposed change

**Replaces:**

> - Send follow-ups to the agent that already has the context while it is useful; start a fresh
>   one when its context is mostly noise.

**With:**

> - Send follow-ups to the agent that already has the context while it is useful, and that includes
>   fixes: once you have merged and triaged the findings, the reviewer that found a defect fixes it,
>   in a worktree of its own, and you review the diff and rerun the checks. Its role changes for that
>   round, so it never signs off its own fix. Start a fresh agent when that context is mostly noise or
>   nearly full, or when a risky fix needs a second pair of eyes.

## What it costs

Three more lines. A reviewer's context is large by the time it reports, so a long fix round on top of
it can cost more than a fresh agent: the last sentence covers that, and it needs judgement. The
reviewer may also defend its own reading of the defect, and it stops being an independent reviewer of
that code, so the next review of a risky fix needs someone else. Reviewers that may go on to fix need
a writable worktree each, which costs disk. It does not apply to work that did not come out of a
review, or to findings whose fix is a design decision.

## How we will know

Friction logs stop showing fresh implementers opened for findings a live reviewer could have fixed,
and the specifications written between a review and its fixes shrink to a short list of what to fix
and what to leave. It did not help if defects start slipping through because the reviewer's fix was
accepted on its word, or if reviewers run out of context in the middle of a fix.

## Seen again

## Decision
