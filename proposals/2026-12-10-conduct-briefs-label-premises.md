---
skill: conduct
target: skills/conduct/SKILL.md, section 7 "Briefs"
kind: sharpen
status: accepted
filed: 2026-12-10
filed-by: claude-opus-5-5
skill-version: 0.8.0
---

# A brief labels what it says about the system: verified, wanted, or assumed

## Friction

When the orchestrator briefs an investigator, a researcher or a reviewer, it describes the current
system as background, and part of that background is its own belief rather than a checked fact: a
library it assumes is in use, a mechanism it assumes drives a behaviour, or the features it wants
listed beside the features that exist. The agent takes the background as true and spends its first
effort discovering that it is not. It is worst when an investigation and a research brief go out in
parallel, so the map that would correct the premises does not exist yet.

## Evidence

- **Instances:** 3, across 3 separate tasks (one investigation, one external research, one review)
- **Projects:** one
- **Cost each time:** a detour of several searches, or a trip into another component, to refute the
  premise before the real question could be answered; in the research case the recommendation had to
  be rebuilt around the real mechanism. Each agent caught the error, so nothing wrong shipped.
- **One example,** rewritten so it could be any project: the orchestrator asked a researcher to
  compare "the library the app uses for this" with a hand-rolled alternative. The app used no such
  library; it had its own implementation. The researcher spent its first searches establishing
  that, and the investigator running in parallel reported the same correction.

## Why this is the skill's

The nearest default is "**Do not hand over your conclusion.** The investigator gets the question, not
your hypothesis". It is aimed at the answer, so it did not register for premises: an orchestrator
does not think of "the app uses X" as a hypothesis, it thinks of it as context. "Context as paths,
not pasted content" pushes toward pointers but says nothing about the orchestrator's own claims.
Considered elsewhere: the project's knowledge file (it only helps once a fact is verified, which is
the problem here) and the orchestrator's own brief habits (where it failed three times). Every
orchestrator writes background into briefs, so the default belongs in the skill.

## Proposed change

**Replaces:**

> - **Do not hand over your conclusion.** The investigator gets the question, not your hypothesis;
>   the reviewer gets the code and the spec, not the implementer's report. An agent handed a
>   conclusion tends to confirm it.

**With:**

> - **Do not hand over your conclusion.** The investigator gets the question, not your hypothesis;
>   the reviewer gets the code and the spec, not the implementer's report. An agent handed a
>   conclusion tends to confirm it.
> - **Label what you say about the system:** verified (with its pointer), wanted (not built yet) or
>   assumed. A brief written before the investigation that would check it says its premises are
>   unverified, so the agent tests them instead of building on them.

## What it costs

One bullet, two lines. Briefs grow slightly: a label per claim, or one sentence saying all background
is unverified. It can be over-applied by labelling trivial facts until the brief bloats; it asks for
labels on claims about the system, not on the goal or the rules. It is not needed when a brief carries
no background beyond paths.

## How we will know

Friction lines of the form "the brief said X exists or works this way, and it does not" stop
appearing, and agents report a wrong premise as a one-line finding instead of a detour. If agents
still detour on premises that were labelled assumed, labelling is not enough and the fix is ordering:
investigate before briefing research that depends on it.

## Seen again

## Decision

Accepted in v0.9.0, with shorter wording and in a different place.

- The existing bullet was extended, not followed by a new one: "Do not hand over your conclusion,
  or a guess as a fact", ending "in the background you give, mark what you have not checked as
  assumed, and what is not built yet as wanted". Two labels where it matters, not three on
  everything: an unmarked statement is taken as checked.
- `handoff` already had this as orchestrator lesson I29 ("Back every factual statement in a spec
  or brief with file:line or a command"). It did not reach `conduct` orchestrators, so section 7
  now says that `handoff`'s guides and orchestrator lessons hold for native briefs too.
- The example above was reworded by the maintainer to name no component.
