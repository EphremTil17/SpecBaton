---
skill: conduct
target: skills/conduct/SKILL.md, section 5 "Roles" (the reviewer row)
kind: sharpen
status: accepted
filed: 2026-12-10
filed-by: claude-opus-5-5
skill-version: 0.8.0
---

# A reviewer may test the tests and run static checks, in throwaway copies

## Friction

A reviewer's strongest evidence that new tests pin the behaviour they claim is to break the code on
purpose and watch a test fail, and its cheapest evidence for some findings is a static checker. When
the role says "read-only, may run tests", reviewers of implementation work either skip both, stop to
ask whether a scratch copy counts as read-only, or improvise costly workarounds because they believe
they may not create a worktree.

## Evidence

- **Instances:** 5, across 4 review tasks
- **Projects:** one
- **Cost each time:** findings that stayed arguments instead of proofs (tests that did not pin the
  behaviour went unproven for a round), a question back to the orchestrator, or a multi-gigabyte
  build-cache copy and its build time to mutate outside a worktree; one accessibility finding stayed a
  judgement call that the platform's linter would have settled mechanically.
- **One example,** rewritten so it could be any project: a reviewer suspected the new tests would
  still pass if the feature's reset logic were deleted. Read-only, it could only argue the point. In
  the next round, allowed a throwaway worktree, it deleted the logic, every test still passed, and the
  finding became a proven major with three surviving mutants, all fixed in the following round.

## Why this is the skill's

The role table says `reviewer | read-only, may run tests`. The `handoff` skill's
`references/reviewing.md` already asks reviewers to mutation-test fixes "in a scratch worktree", but a
reviewer spawned natively under `conduct` is briefed from conduct's role line, not from handoff's
reference, and "read-only" reads as a ban on any copy. Considered elsewhere: adding it to each review
brief (the orchestrator did after the second instance; it worked, but has to be remembered every time)
and the project's knowledge file (this is not about any project). The role line is what every review
brief inherits.

## Proposed change

**Replaces:**

> | reviewer | read-only, may run tests | strongest, highest practical effort | independent verification |

**With:**

> | reviewer | read-only on the work; may run tests and static checks, and break the code on purpose in a throwaway copy to test the tests | strongest, highest practical effort | independent verification |

## What it costs

One longer table cell. Reviews that mutate take longer and use more disk and compute; mutations pay
only where a change claims behaviour its tests should pin, and the orchestrator still scales review
to risk. It can misfire if a reviewer mutates the shared worktree instead of a copy; the wording says
throwaway. It does not apply to reviews of documents or designs with no tests.

## How we will know

Reviewers stop asking whether a scratch copy is allowed, and findings of the form "the tests do not
pin X" arrive with a surviving mutant as evidence rather than as an argument. If reviewers still do
not mutate, the cause is the brief's time or scope limits, not the role line.

## Seen again

## Decision

Accepted in v0.9.0, with a shorter cell: "no edits to the work; runs tests and static checks, and
may break the code in a throwaway copy to test the tests".

Two additions the proposal did not ask for:

- The line under the table told Claude Code to spawn read-only roles as `Explore`, which has no
  edit tools; it now says a reviewer that breaks code in a copy needs `general-purpose`.
- Section 7 points at `handoff`'s `references/reviewing.md` for how a reviewer works, since that
  guide already described this and native reviewers never saw it.
