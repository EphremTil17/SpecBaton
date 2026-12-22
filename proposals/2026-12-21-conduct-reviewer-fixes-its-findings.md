---
skill: conduct
target: skills/conduct/SKILL.md, section 8 "Rounds" (the follow-ups bullet)
kind: sharpen
status: open
filed: 2026-12-21
filed-by: claude-opus-5-5
skill-version: 0.9.1
---

# Findings go back to the reviewer that found them to be fixed, and reuse stops before an agent gets huge

## Friction

When a review finds defects, the orchestrator opens fresh implementers for the fixes and writes them
a specification. The reviewer has already read the code, traced the cause and often has a failing
test and a tried fix, so the new agent spends most of its context rebuilding what another agent still
holds, and the orchestrator spends its own on a specification that repeats the review. The loop from
finding to fix gets slower and costs more, with no gain in quality: the reviewer usually runs at a
higher effort than the implementer that replaces it.

The opposite mistake costs as much. Told to reuse agents, the orchestrator kept two of them for a
whole feature: each reviewed the plan, built one half, then reviewed the other's half. An agent sends
its whole conversation again with every step, so each step cost more than the one before, and the last
job, reading a half it had never seen, gained little from what it already held.

## Evidence

- **Instances:** 1 fix round: two fresh implementers after a review by four agents. Filed after one
  instance, at the user's request, because it was costly.
- **Projects:** one
- **Cost each time:** about 400,000 to 500,000 tokens of rebuilt context (the user's estimate), plus
  a long specification.
- **Reuse without a limit, measured:** 1 instance, same project, raised by the user. One agent did
  three jobs in 73 steps and ended with a context of 719,000 tokens, having reread 33 million; the
  other did the same in 59 steps and ended at 528,000, having reread 19.5 million. Rereading was close
  to half of the first one's cost at list prices, although cached text costs a small fraction of the
  input price. A step at 700,000 tokens rereads about five times as much as one at 150,000.
- **One example,** rewritten so it could be any project: a reviewer proved with a failing test that a
  retry loop never tried the last working address, and tried a fix that passed. The orchestrator
  wrote the finding into a specification and started a new agent, which had to read the same files
  before it could make the same change.

## Why this is the skill's

Section 8 already says "Send follow-ups to the agent that already has the context while it is
useful". That leaves two gaps. "Useful" names no size, so nothing told the orchestrator when to stop.
And fixes did not register because "follow-ups" reads as questions about a report, while the role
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
>   round, so it never signs off its own fix.
> - An agent rereads its whole context with every step, so reuse has a size limit. Start a fresh one,
>   from the written specification and report, when the next job is long (more than about ten steps)
>   and on files the old one has not read, when its context passes about 300,000 to 400,000 tokens,
>   when that context is mostly noise, or when independent eyes matter: a review, a risky fix.

## What it costs

Eight more lines. The two numbers are estimates from one session with one model and its cache prices:
a fresh agent there would pay for its own reading after roughly ten steps. They will differ elsewhere and need
judgement; the reason beside them is what should last. A reviewer's context is large by the time it
reports, so a long fix round on top of it can still be the wrong choice. The
reviewer may also defend its own reading of the defect, and it stops being an independent reviewer of
that code, so the next review of a risky fix needs someone else. Reviewers that may go on to fix need
a writable worktree each, which costs disk. It does not apply to work that did not come out of a
review, or to findings whose fix is a design decision.

## How we will know

Friction logs stop showing fresh implementers opened for findings a live reviewer could have fixed,
and the specifications written between a review and its fixes shrink to a short list of what to fix
and what to leave. It did not help if defects start slipping through because the reviewer's fix was
accepted on its word, or if reviewers run out of context in the middle of a fix. Agents' final
contexts stay under the limit, and reviews of work an agent has not seen are opened fresh.

## Seen again

## Decision
