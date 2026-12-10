---
name: handoff
description: Runs spec-driven delegation between two agents. An orchestrator writes a handoff spec (goal, invariants, fixed decisions, scope, adversarial acceptance cases, verification commands); an implementer executes it and reports evidence per case; the orchestrator reviews and either accepts or requests changes, round by round. Use when delegating coding work to another agent or model, when asked to implement or review a handoff spec (files under `.agents/handoffs/`), or when the user mentions a handoff, a spec sheet, or spec-driven delegation. Its partner skill, `conduct`, from the same repository, covers delegating to the agent's own native subagents while keeping the orchestrator's context small; load both.
---

# Handoff

One agent decides what must be true; another writes the code; neither trusts the other's word.
Every change is a folder under `.agents/handoffs/` in the project, next to what the project has
taught its agents:

```text
.agents/
  handoffs/0003-gateway-admin-block/
    spec.md       orchestrator: the contract (frontmatter holds status and round);
                  the implementer may add rows to its Amendments table
    report.md     implementer: one section per round, evidence for every acceptance case
    review.md     orchestrator: one section per round, amendments judged, findings, verdict
  knowledge.md    facts about this project, read by every agent, added to by implementers
  lessons/        model behaviour this project's reviews found, sent in every brief here
```

The spec is self-contained. It carries its own implementer contract, so any agent in any tool can
execute it from a single message, with or without this skill installed.

**Its partner, `conduct`.** SpecBaton ships two skills meant to be used together. `conduct` runs
the session: it keeps the orchestrator's context for decisions, so the session lasts, and sends
investigation, implementation and review to the agent's own subagents. `handoff` takes over when
the work goes to another vendor's model, to a session the user watches, or needs a trail of
spec, report and review. An orchestrator that has native subagents loads both.

## Pick your role

| You are asked to… | Role | Read |
| :-- | :-- | :-- |
| orchestrate: delegate, dispatch, review (start here) | orchestrator | `references/orchestrating.md` |
| delegate to your own subagents, keeping your context small | orchestrator | the `conduct` skill |
| write a spec, plan work for another agent | orchestrator | `references/writing-specs.md` |
| implement a handoff / `spec.md` | implementer | `references/implementing.md` |
| review what an agent delivered against a spec | orchestrator | `references/reviewing.md` |
| send a handoff to another agent (manual, or `agy` in tmux) | orchestrator | `references/dispatch.md` |

Read the reference for your role before you start. Each is short. An orchestrator reads
`references/orchestrating.md` first, once per session: it holds the working method and the costs
learned so far. It also reads this machine's setup file (`handoff.py setup`), which names the
orchestrator and implementer models, how briefs reach the implementer, and the owner's
preferences. The skill itself names no model or platform as a default.

## Lifecycle

```text
draft → ready → implementing → in-review → accepted → closed
                     ↑              ↓
                     └── changes-requested
```

- The orchestrator moves `draft → ready`, `in-review → changes-requested | accepted`, `accepted → closed`.
- The implementer moves `ready | changes-requested → implementing` (this starts a new round) and `implementing → in-review`.
- `accepted` means the diff is approved. Merging, deploying and verifying the live system stay with
  the orchestrator or the human, never the implementer.

## Commands

`scripts/handoff.py` uses only the Python standard library. Run it from anywhere inside the project.

```sh
H=<this skill's folder>/scripts/handoff.py         # the folder that holds this SKILL.md
python3 $H new "Block admin paths on the gateway"   # creates 000N-slug/spec.md from the template
python3 $H new --audit "Gateway security audit"      # security-review template: authorization, rules of engagement, findings
python3 $H check 3                                   # lint the spec (and the latest report round)
python3 $H status 3 ready                            # validated status change
python3 $H brief 3                                   # message to paste into the implementing agent
python3 $H brief 3 --role reviewer                   # message for an independent reviewing agent
python3 $H round 3 report                            # append a report round skeleton (implementer)
python3 $H round 3 review                            # append a review round skeleton (orchestrator)
python3 $H list                                      # all handoffs with status and round
python3 $H stats                                     # review findings per implementer and category
python3 $H setup                                     # this machine's models, dispatch, preferences (--init)
python3 $H lesson add 3 "…" --domains backend --finding R1-2  # a project lesson, PI1 (--for orchestrator, --model)
python3 $H lesson seen A1 3 --finding R1-2          # a known lesson recurred: count it in the project
python3 $H lesson list [3]                          # lessons that apply to handoff 3, or all
```

The CLI writes only into the project's `.agents/`; the installed skill is never modified.

Fill in the spec's `implementer:` field (`model / tool / effort`) and its `domains:` (`security`,
`backend`, `frontend`, `infrastructure`, `data`), and give every review finding a category:
`brief` sends only the lessons for those domains, and `stats` turns findings into the evidence
for per-model profiles.

IDs accept `3`, `0003`, `0003-gateway-admin-block`, or a unique part of the slug.
`HANDOFF_DIR` overrides the location (default: `<git root>/.agents/handoffs`).

## Rules that hold in every role

1. **Evidence or it did not happen.** A case passes only with the command and the observed output
   that show it. Mock-only and not-run are reported as such, never as passing.
2. **The spec changes in the open.** The orchestrator owns it. An implementer who finds it wrong
   or incomplete adds a row to its Amendments table, with evidence, and carries on; it edits
   nothing else. The CLI lists every other edit made during a round, and the orchestrator
   ratifies or rejects each amendment before accepting.
3. **Every review finding the spec should have caught becomes a new acceptance case**, so the
   next round, and every later regression, is tested for it.
4. **Implementation happens on the handoff's branch in a separate worktree**, never in a checkout
   that is deployed or in use.
5. **Delegate only what is worth a spec.** If writing the spec costs about as much as writing the
   change, the orchestrator does it directly.

6. **Every review ends in lessons and project knowledge, kept apart.**
   - A **lesson** is a pattern of model behaviour that would recur in any project of its domain,
     tagged with domains. It is recorded in the project that found it, in `.agents/lessons/`,
     and reaches the skill's `lessons/` only when the maintainer promotes it, once it holds
     beyond that project. `brief` hands each implementer both tiers' lessons for its spec's
     domains, and orchestrators read them before writing a spec. A lesson that keeps recurring
     while briefed is a limit of the model, recorded in its Profile.
   - **Project knowledge** is how one project actually behaves, the facts an agent could miss
     while investigating. It lives in that project, in `.agents/knowledge.md`, and `brief`
     tells every agent on the project to read it first.
