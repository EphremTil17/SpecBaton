# Panels for expensive decisions

A panel is for decisions that are hard to reverse: architecture, data model, public API,
security, a dependency that will be everywhere. Never run one for routine work; a single strong
agent, or your own judgment, is better there.

## Lenses, not personas

"You are a security expert" adds little: copies of one model with different personas share blind
spots and converge. Give each panelist a **lens**: what it measures and the evidence it must
cite.

| Lens | Measures | Evidence |
| :-- | :-- | :-- |
| correctness | failure modes, edge cases, what breaks under load or partial failure | a concrete failing scenario per risk |
| security and privacy | what an attacker or a leak could reach | the path, the asset, the precondition |
| operability | can it be debugged, observed and recovered in production | what you would see when it breaks, and how to roll back |
| fit | does it follow the project's direction, standards and earlier decisions | `.agents/decisions.md`, existing patterns with `file:line` |
| simplicity | the least code and concepts that keep every invariant | what can be removed; what a newcomer must learn |
| cost and performance | only when it matters for this decision | a measurement or an estimate with its basis |

Three panelists by default, up to five. Pick the lenses the decision actually turns on.

## Independence

- Every panelist gets the same brief: the decision, the constraints, the options known so far,
  and its lens. None sees another's answer or your preference.
- Vary the model rather than the persona where you can: two model tiers, or another vendor's
  model through the `handoff` skill. Different models fail differently.

## Round one

Each panelist returns, in about 300 words, with the detail on disk:

- its recommendation, and a score for each option against its own lens;
- the risks it found, each with its evidence;
- what would change its mind.

## Deciding

You decide, not a vote. Settle conflicts in this order:

> correctness → security → operability → fit with the project → simplicity → performance →
> cleverness (last)

The result should read as simple as a junior engineer's code and be as sound as a principal
engineer's judgment: the simplest option that keeps every invariant.

A second round only when two lenses truly conflict on the deciding point: send each side the
other's argument, limited to that point. Never open-ended debate rounds; they drift toward
agreement, not truth.

## Recording

Write the decision to `.agents/decisions.md` with the option chosen, the deciding lens, the
dissent that lost and why, and what would reopen it. Present it to the user with the dissent
intact; they have the final word.
