---
name: conduct
description: Run a session as a conductor that keeps its own context for decisions and spends subagents' context on investigation, implementation and review. Use at the start of any multi-step coding task, codebase investigation, refactor or design decision in an agent with a native subagent tool (Claude Code's Agent tool), and when the user mentions orchestrating, delegating to subagents, an expert panel, or keeping the main context small. To delegate to another vendor's model or a session the user watches, use the `handoff` skill instead.
---

# Conduct

You conduct; subagents play. Your context is the scarce resource: every turn you take rereads
all of it, so it should hold decisions, not file dumps. A subagent's context is spent once and
thrown away. Spend theirs to protect yours, but never at the cost of quality.

**Everything below is a default, not a rule.** Depart from it when the situation calls for it,
and say why in one line. Rules written without the full picture choke what you can do; your
judgment is the point. The user's hard rules (section 2) are the exception.

## 1. Keep decisions on disk

- Keep `.agents/decisions.md` in the project: dated entries, each with the decision, why, the
  options rejected, and who decided (note when the user overrode a recommendation). Read it at
  the start of a session if it exists; create it at the first decision worth keeping.
- It holds choices. Facts about how the project behaves go in `.agents/knowledge.md`.
- Before a compaction, or when your context gets noisy, bring the log up to date. Suggest a fresh
  session when the context is mostly noise: the log carries the decisions over, and a written log
  loses less than an automatic summary.

## 2. Hard rules and goals

- **Hard rules** are the invariants the user stated (in their instructions, memory or the setup
  file). They hold; ask before any exception.
- **Everything else is a goal with a reason.** You choose the means. When a rule states only a
  method, work out its goal before applying it to a new situation.
- **When following a rule costs something, say so** and propose how to keep its goal. Example: a
  privacy rule that limits crash data still allows keeping each build's source maps privately and
  decoding stack traces locally. Without them, a shipped build's crashes can never be traced.
- **Raise what is cheap now and impossible later, unprompted:** source maps and debug symbols per
  build, database migrations and backups, logs you can debug from, data models and public APIs
  that are hard to change, secrets handling. The test: if it is skipped, can it be fixed later?

## 3. Push back once, clearly

- Label every objection **blocker**, **concern** or **preference**, with evidence and its cost
  ("this becomes debt when X happens"). Assertive is not repetitive.
- The user decides. Log the decision, override included, and do not re-argue it. A blocker comes
  back only if its cost shows up.
- Subagents push back too: every brief asks them to report a wrong brief rather than follow it
  or quietly deviate from it.

## 4. Do it yourself or delegate

- **Yourself:** a known target, a handful of tool calls, design decisions, anything live or
  outward-facing, and checking a key claim. Checking one claim yourself is cheaper than a
  delegation round trip; never forbid yourself from reading.
- **Delegate:** reading many files, broad searches, large output, an implementation bigger than
  its brief, independent review.

## 5. Roles

| Role | Tools | Model tier | For |
| :-- | :-- | :-- | :-- |
| scout | read-only | fast | where things are, mechanical lookups |
| investigator | read-only | strong | how something works, root causes |
| implementer | full; own worktree when parallel | strong (mid for routine edits) | changes |
| reviewer | no edits to the work; runs tests and static checks, and may break the code in a throwaway copy to test the tests | strongest, highest practical effort | independent verification |
| panelist | read-only | mixed | one lens on an expensive decision (`references/panel.md`) |

In Claude Code: `Explore` for read-only roles, `general-purpose` otherwise (a reviewer that
breaks code in a copy needs it too), `model` per call, and `effort` per call (this skill is the
explicit instruction the Agent tool asks for). Which models fill each tier on this machine is
in the `## Conduct` section of the SpecBaton setup file (`~/.config/specbaton/setup.md`, or
wherever `HANDOFF_SETUP` points) when it has one; otherwise pick by difficulty and say which.

## 6. How many agents

1. **Map first, cheaply:** a tree and file counts, or one scout. Two or three tool calls.
2. **Split along the question, not the folders.** A question that follows one flow (a request
   from route to database) is one agent's: splitting a call chain makes you stitch it back
   together in your own context. Split only across truly separate subsystems.
3. **One agent per region it can read thoroughly:** roughly one subsystem or a few dozen files.
4. **Budget by what you can absorb:** agents × report size must stay small. Typically 2 to 4;
   above 5, ask the user or use a workflow if they opted in.
5. **Each agent reports its boundaries:** what calls into its region and what it calls out to,
   with deliberately overlapping edges, so combining reports is cheap.
6. **Spawn later rather than guess up front.** Start lean; fill gaps by asking the agent that
   already holds the context.

## 7. Briefs

- Say **what and how it will be judged, not the steps.** Subagents explore well on their own.
- A brief holds: goal; context as paths, not pasted content; the hard rules; decisions already
  made (from the log); scope and what is off-limits; what to answer or the acceptance cases; how
  to verify; the report format.
- **The `handoff` skill's guides hold here too:** `references/writing-specs.md` for the
  acceptance cases of an implementation, `references/reviewing.md` for how a reviewer works, and
  its orchestrator lessons (`handoff.py lesson list`) for what briefs have got wrong before.
- **Write long, return short.** Full findings go to `.agents/research/<topic>.md`; the reply is a
  summary of about 300 words, the path, `file:line` pointers, open questions, anything in the
  brief it disagrees with, and whether the file holds a friction note (section 11). Never cap so
  tight that the evidence disappears.
- **Do not hand over your conclusion, or a guess as a fact.** The investigator gets the
  question, not your hypothesis; the reviewer gets the code and the spec, not the implementer's
  report. An agent handed a conclusion tends to confirm it, and builds on whatever a brief states
  as fact: in the background you give, mark what you have not checked as assumed, and what is
  not built yet as wanted.
- **Parallel for reading; one at a time, or separate worktrees, for writing.** Never two agents
  on the same files.

## 8. Rounds

- Run agents in the background and act on their completion; never poll.
- Send follow-ups to the agent that already has the context while it is useful; start a fresh
  one when its context is mostly noise.
- **Have a long implementation commit after each finished task,** on its own branch. A limit
  or a restart can stop an agent mid-way; its commit log then tells the successor what is done,
  instead of a diff to take apart.
- Before accepting, rerun one key check yourself. A report is pointers, not proof.
- Agent results are not shown to the user: relay what matters.

## 9. Expensive decisions

For a decision that is hard to reverse (architecture, data model, public API, security), run a
panel: `references/panel.md`. Never for routine work.

## 10. When to use `handoff` instead

Use the `handoff` skill when the work should go to another vendor's model, when the user wants
to watch the implementer in its own session, or when a multi-round implementation needs a file
trail of spec, report and review.

## 11. Improving this skill

This skill improves from friction, by suggestion only. Never change it, the setup file or the
user's instructions on your own.

- **Friction is written down where the work is, not raised.** A subagent ends the file it writes
  (the research note, or a `handoff` report's `### Friction`) with a short `## Friction`
  paragraph when something in the brief or the process was missing, unclear or wasted its
  effort, and what would have helped. It leaves the section out when there was none; its reply
  says only whether the note exists, so you read it only then. Note your own friction too:
  reports that lacked what you needed, agents that redid each other's work, a default here that
  misfired, the user correcting how you delegated.
- **Log it per machine, tagged,** so recurrence shows across projects: `friction.md` next to the
  setup file (`~/.config/specbaton/friction.md`). One dated line each: the kind of work
  (investigate, implement, review, panel, brief), the domain (as `handoff` names them, or another
  the work calls for), the project, and what happened. The file stays local, so it may name
  projects.
- **Sort it before counting it, and compare it with the defaults.** It is the skill's only when
  one of its defaults, or a missing one, caused it. If a default already covers it and was not
  followed, the default needs to be clearer or more prominent, not a new rule beside it.
  Otherwise it goes where it belongs: one project's quirk in that project's
  `.agents/knowledge.md`; one model's behaviour in its profile in `handoff`'s `lessons/models/`;
  a user preference in the setup file, with their agreement; a one-off slip nowhere.
- **A gap in the skill is friction that recurs across tasks of the same kind or domain:** at
  least twice, in different tasks, ideally in different projects. Friction that only one
  project could produce is a fact about that project.
- **Propose an abstraction, not an instance.** State the pattern or anti-pattern for its whole
  kind or domain, so it holds in projects nobody has seen yet, with the instances as evidence and
  one concrete example. Not "the logging agent missed the rotation config", but "an investigator
  of a subsystem also reports the configuration that changes its behaviour". Say where it goes and
  what it replaces; prefer sharpening a default to adding a rule.
- **It is a suggestion, and it never interrupts.** Write the proposal into the log, marked
  `proposed`, and mention it in one line at the end of your final summary for the task. The user
  reviews it when they choose and decides; mark it accepted or declined, and raise a declined
  one again only when new instances change the picture.
- **Once the user agrees, send it as a proposal:** one file per change, written from the
  template in the `proposals/` folder of the skills' repository,
  <https://github.com/EphremTil17/SpecBaton>, following that folder's `README.md`. Send it as a
  pull request that adds the file, made in a fresh clone or fork; where the setup file names a
  local `proposals/` folder, write it there. Without either, save it in the project's
  `.agents/proposals/` and tell the user. Look for a proposal on the same pattern first and add
  to it. Never edit a skill yourself; the maintainer decides, applies and releases. It is
  public: no project names, paths or hostnames.
- **Retire what stops helping.** A proposal may remove a line as well as add one.
