---
id: {{id}}
title: {{title}}
status: draft
round: 0
created: {{date}}
branch: handoff/{{id}}-{{slug}}
base: {{base}}
implementer:
domains:
---

# {{title}}

## Goal

<!-- One or two sentences: the observable outcome when this is done. -->

## Context

<!-- What the implementer cannot see in the code: why this change exists, prior findings, the
files that matter. Point at files and lines instead of pasting them. -->

## Invariants

<!-- What must never become true, including while dependencies fail. Every invariant is covered
by at least one acceptance case. -->

- INV-1:

## Decisions

<!-- Choices already made. The implementer follows them; disagreement goes to the report's
Questions, not into the code. -->

-

## Scope

- **Change:**
- **Do not touch:**
- **Out of scope:**

## Acceptance cases

<!-- Concrete inputs and expected results. For every behaviour, include how it is attacked or how
it fails, not only the happy path. Kinds: normal, adversarial, failure, regression. -->

| ID | Kind | Given / input | Expected |
| :-- | :-- | :-- | :-- |
| AC-1 | normal | | |
| AC-2 | adversarial | | |

## Verification

<!-- Exact commands, each with the boundary it proves (unit, integration, real dependency). The
implementer runs all of them and reports exit codes and key output. -->

```sh
```

## Amendments

<!-- The implementer's section. When this spec is wrong or incomplete, add a row and carry on
with the amended spec. Kinds: context (a fact the spec missed); case (a new acceptance case,
added to the table above under the next AC id and named here); override (drops or loosens a
case, invariant, Decision or Scope: it proceeds, but the orchestrator ratifies or rejects it in
review). -->

| ID | Kind | Change | Why, with evidence |
| :-- | :-- | :-- | :-- |

## Implementer contract

1. Work only on branch `{{branch}}`, in a separate worktree created from `{{base}}`. Never edit a
   checkout that is deployed or in use.
2. Change only what **Scope** allows. Do not deploy, restart services, push, or publish anything.
3. Make every acceptance case pass and run every **Verification** command.
4. Append a round to `report.md` next to this file: every acceptance case with `pass`, `fail`,
   `mock-only` or `not-run` and the command and output that show it; deviations from this spec;
   what you could not verify; questions.
5. Never report a case as passing without that evidence.
6. If this spec is wrong or incomplete (a Decision contradicts the code, a case or a fact is
   missing), amend it under **Amendments** with the evidence and carry on with the amended spec.
   If the answer needs the orchestrator (a design choice, anything touching the live system),
   stop and ask under Questions instead. Edit nothing else here but `status` and `round`;
   review sees every edit made during your round.
7. Commit on the branch as you finish each part of the work, so that an interruption loses
   little (local commits only; never push). When done, set `status: in-review`.
