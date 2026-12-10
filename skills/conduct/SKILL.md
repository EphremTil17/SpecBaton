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
| reviewer | read-only, may run tests | strongest, highest practical effort | independent verification |
| panelist | read-only | mixed | one lens on an expensive decision (`references/panel.md`) |

In Claude Code: `Explore` for read-only roles, `general-purpose` otherwise, `model` per call, and
`effort` per call (this skill is the explicit instruction the Agent tool asks for). Which models
fill each tier on this machine is in the `## Conduct` section of the SpecBaton setup file
(`~/.config/specbaton/setup.md`, or wherever `HANDOFF_SETUP` points) when it has one; otherwise
pick by difficulty and say which.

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
  to verify; the report format. For implementation, the `handoff` skill's
  `references/writing-specs.md` is the guide to adversarial acceptance cases.
- **Write long, return short.** Full findings go to `.agents/research/<topic>.md`; the reply is a
  summary of about 300 words, the path, `file:line` pointers, open questions, anything in the
  brief it disagrees with, and one `Friction:` line (section 11). Never cap so tight that the
  evidence disappears.
- **Do not hand over your conclusion.** The investigator gets the question, not your hypothesis;
  the reviewer gets the code and the spec, not the implementer's report. An agent handed a
  conclusion tends to confirm it.
- **Parallel for reading; one at a time, or separate worktrees, for writing.** Never two agents
  on the same files.

## 8. Rounds

- Run agents in the background and act on their completion; never poll.
- Send follow-ups to the agent that already has the context while it is useful; start a fresh
  one when its context is mostly noise.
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

This skill improves from the friction of using it.

- **Collect friction from both sides.** Every subagent's reply ends with one `Friction:` line:
  what in the brief was missing or unclear, or wasted its effort ("none" is a fine answer). Note
  your own too: reports that lacked what you needed, agents that redid each other's work, a
  default here that misfired, the user correcting how you delegated.
- **Keep it in `.agents/friction.md`:** dated, one line each, with a count when it recurs. Only
  friction about delegating belongs there; facts about the project go in `knowledge.md`.
- **Propose a change when it recurs** (twice, or once if it cost real work or quality), at a
  natural pause, never mid-task. Give the user what happened and how often, the pattern or
  anti-pattern, the exact wording, where it goes, and what it replaces. Prefer sharpening a
  default to adding a rule: the skill stays short, principles rather than procedures.
- **Changes reach the skill only through SpecBaton's repository,** on a branch the user merges,
  never by editing the installed copy, which an update overwrites. Keep proposals free of
  project names, paths and hostnames. The `handoff` skill's `references/reviewing.md`,
  "Promoting a lesson to the skill", has the mechanics.
- **Retire what stops helping.** A proposal may remove a line as well as add one.
