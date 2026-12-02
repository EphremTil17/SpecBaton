---
id: {{id}}
title: {{title}}
kind: audit
status: draft
round: 0
created: {{date}}
branch: handoff/{{id}}-{{slug}}
base: {{base}}
implementer:
domains: security
---

# {{title}}

## Authorization

<!-- Read first. State who owns the system and why this review exists, truthfully and specifically.
Keep the default wording unless something differs. -->

This system is a private, self-hosted project owned and operated by the person who commissioned
this review. You are performing an authorized, defensive security review of its source code and
configuration on the owner's own machine, so that weaknesses are found and fixed before anyone else
finds them. Writing proof-of-concept inputs and requests is expected and in scope: against
throwaway copies freely, and against the running system only as far as the Rules of engagement
allow. No third-party system is in scope: do not send
traffic to external services, and do not copy secrets into your report.

## Goal

<!-- Which part of the system, at which commit, and what the owner wants to learn. -->

## Context

<!-- The section's entry points and trust boundaries; where its inputs come from and where its
outputs go; earlier reviews of this area. Point at files. -->

## Threat model

<!-- Attackers and assets that matter for this section, or a link to the project's shared threat
model plus anything specific here. -->

## Invariants

<!-- The security properties this section must uphold. Each becomes a question below. -->

- INV-1:

## Decisions

<!-- Accepted risks and known issues: do not report these again. -->

-

## Scope

- **Change:** nothing in the code. The only files you write are `report.md` and anything under a
  scratch directory you create outside the repository.
- **Do not touch:**
- **Out of scope:**

## Rules of engagement

<!-- Defaults. Adjust per audit, and say which audit credentials and redacted files you provide. -->

- **Configuration:** read the redacted configuration the orchestrator provides (every key with its
  real value, secrets shown as `<set, N chars>`) and any non-secret file freely. Do not open files
  holding secret values (`.env`, credential, token and key files): everything you read leaves this
  machine, and a test credential exercises the same code as a real one.
- **Live system:** by default, nothing. If this audit allows live probing, list here exactly which
  read-only commands and which audit credentials. Never start, stop, restart or reconfigure it,
  never inspect its environment, and never edit its state or generated files.
- **Environment:** set `TMPDIR` to your scratch directory. Name every container, network and
  volume you create with the prefix given here, and publish ports on `127.0.0.1` only. Remove
  only what you created, by exact name (`docker rm -v`); never sweep a shared directory.
- **Anything destructive or state-changing** (restarts, crashes, floods, corrupt files, failing
  dependencies) happens only on throwaway copies you create: containers, temp directories,
  extracted sources.
- Every finding needs a reproduction, or is labelled `plausible` with the exact reasoning and what
  would confirm it.
- Clean up every container, file and test credential you created.

## Acceptance cases

<!-- For an audit these are the questions the review must answer, each with evidence. Kinds:
normal (coverage), adversarial (attack this), failure (what happens when X fails). -->

| ID | Kind | Given / input | Expected |
| :-- | :-- | :-- | :-- |
| AC-1 | adversarial | | answered with evidence: finding IDs or "no issue, because …" |

## Verification

<!-- How to stand up the throwaway environment, and which commands produce evidence. -->

```sh
```

## Severity

Rate by the realistic exploit path: name the attacker, what they must already have, and the asset.

| Severity | Use when |
| :-- | :-- |
| blocking | An attacker from the threat model, with no special preconditions, can compromise an asset today: read secrets, bypass authentication, run code, or take the service down persistently. |
| high | A realistic path breaks an invariant but needs one plausible precondition (a valid token, a specific supported configuration, a user action), or a promised security control is missing. |
| medium | A control is weaker than promised but no practical exploit exists (for example, reduced entropy that is still infeasible to guess online), or a supported configuration loses availability. |
| low | The attacker must already hold equal or greater access (write access to owner-only state, a host shell), or the issue is defense in depth, diagnostics, or a documentation mismatch. |

## Amendments

<!-- The auditor's section. When this spec is wrong or incomplete, add a row and carry on with
the amended spec. Kinds: context (a fact the spec missed); case (a new question, added to the
table above under the next AC id and named here); override (drops or narrows a question,
invariant, Decision or Scope: it proceeds, but the orchestrator ratifies or rejects it in
review). An override never widens the Rules of engagement. -->

| ID | Kind | Change | Why, with evidence |
| :-- | :-- | :-- | :-- |

## Implementer contract

1. Read **Authorization** and **Rules of engagement** first. This is an authorized, defensive
   review of the owner's own system.
2. Change no code. Work only in the material **Scope** names (an exported snapshot, or a worktree at
   `{{base}}`); write nothing but `report.md`, this spec's **Amendments** and your own scratch
   directory.
3. Answer every acceptance case with evidence in `report.md`. Its result is `answered` (no issue,
   with the evidence), `finding` (with the finding IDs) or `not-answered` (with the reason).
4. Report each finding under a `### Findings` heading as `#### F-n [severity] title` with:
   attacker, entry point, steps to reproduce, observed result, impact, confirmed or plausible, and
   the smallest fix you would suggest. Severity follows the **Severity** table above.
5. Do not report accepted risks listed under **Decisions**. Do not pad: "no issue found, because …"
   with evidence is a valid answer.
6. If this spec is wrong or incomplete (a question cannot be answered as asked, a fact is
   missing, a Decision contradicts the code), amend it under **Amendments** with the evidence and
   carry on. Anything that would need more access than the Rules of engagement give goes under
   Questions instead. Edit nothing else here but `status` and `round`.
7. Commit `report.md` changes only if the orchestrator asks; never push. When done, set
   `status: in-review`.
