# SpecBaton

Spec-driven delegation between coding agents. One agent decides what must be true, another does
the work, and neither takes the other's word for it. The baton is a folder of three Markdown files.

SpecBaton ships two agent skills:

- **`handoff`**: spec-driven delegation to another agent or model, made of instructions,
  templates, accumulated lessons, and a small standard-library Python CLI. Most of this README
  is about it.
- **`conduct`**: how an orchestrator delegates to its own platform's subagents (Claude Code's
  Agent tool) while keeping its context for decisions: a decision log, hard rules versus goals,
  pushing back, how many agents to send, briefs that write long and return short, panels
  for expensive decisions, and proposing improvements to itself from recurring friction. Two Markdown files, no CLI. It hands work to `handoff` when another
  vendor's model or a watched session is needed.

The roles in `handoff` are:

- **Orchestrator:** a strong model trusted with judgment. It writes the spec, dispatches it,
  reviews the evidence, records lessons, and lands the change. SpecBaton was developed with
  Claude Opus in this role.
- **Implementer:** any agent that can read Markdown and run a shell command, such as Antigravity
  (`agy`), Codex, Claude Code, Cursor or OpenCode.

The skill names no model and no platform as a default. Each machine says which model plays each
role, how a brief reaches the implementer and what its owner prefers in one setup file outside
the skill: `handoff.py setup` prints it, and `setup --init` creates it from a template.

## Why not Spec Kit, OpenSpec or Kiro

Those tools specify *what to build*: requirements, user stories, WHEN/THEN scenarios, a plan and a
task list. Strong models already plan well inline, so that layer adds documents more than accuracy.

What goes wrong in practice is the hand-over between agents:

- the implementer makes the listed cases pass and never looks for the bypass;
- the report says "fixed" where the evidence is a mock, or nothing;
- review findings are fixed once and never become tests;
- the same mistakes recur in the next handoff;
- the work lands in the wrong checkout.

SpecBaton targets exactly that:

- invariants and adversarial acceptance cases in the spec;
- evidence per case in the report;
- amendments: the implementer corrects a wrong spec in the open and carries on, and review
  judges every correction;
- findings that become new cases;
- domain-level lessons about model behaviour, learned in a project and promoted to the skill once
  they hold beyond it;
- a per-project knowledge base of facts an agent could miss;
- a lifecycle the CLI enforces.

## Layout

```text
skills/conduct/                  the conduct skill: SKILL.md, and references/panel.md
skills/handoff/                  the handoff skill: what an install links or copies
  SKILL.md                       entry point: roles, lifecycle, commands, rules
  references/
    orchestrating.md             the orchestrator's playbook: start here as the orchestrator
    writing-specs.md             how to write a spec the implementer cannot misread
    dispatch.md                  getting the brief to the implementer (manual, agy in tmux)
    implementing.md              the implementer's guide
    reviewing.md                 review, severity, finding categories, lessons
  resources/                     templates: spec, audit spec, report and review rounds, knowledge
                                 base, machine setup
  lessons/                       lessons promoted from projects, per kind of work and per model,
    implement.md  audit.md       by domain; the CLI only reads them
    models/<model>.md            per-model lessons and profile
  scripts/handoff.py             the CLI (Python 3.10+, standard library only)
  examples/                      a complete spec from a real review cycle
proposals/                       changes proposed to the skills: the template, the rules, and
                                 every proposal with its decision
CONTRIBUTING.md                  how to send a proposal, by pull request or locally
docs/                            documentation about the repository itself
  changelog/                     one file per release, with an index
  versioning.md                  the version scheme and how to cut a release
```

In a project that uses it, everything the CLI writes is under `.agents/`:

```text
.agents/
  handoffs/0001-block-admin-paths/
    spec.md        orchestrator: the contract; frontmatter holds status, round, branch, base;
                   the implementer may add rows to its Amendments table
    report.md      implementer: one "## Round N" per pass, evidence for every case
    review.md      orchestrator: one "## Round N" per review, amendments judged, findings, verdict
  knowledge.md     facts about this project; implementers add to it, review checks every change
  lessons/         lessons this project's reviews found (IDs PI1, PA1, PM1), and recurrences of
                   the skill's lessons here
```

Every worktree of a repository resolves to the main checkout's folder, so an implementer in a
linked worktree sees the spec whether or not it is committed.

## Install

SpecBaton needs Python 3.10+ and git wherever your agents run. Install it once per machine, for
the agent that orchestrates. Implementers need nothing installed: every spec carries its own
contract, and every brief gives the full path to the CLI.

### With the skills CLI

```sh
npx skills add EphremTil17/SpecBaton --skill handoff conduct -g
```

The two skills are one system: install them together. The
[skills CLI](https://github.com/vercel-labs/skills) (Node.js 22.20 or later) installs both for
every coding agent it finds on the machine: Claude Code, Codex, Cursor, OpenCode, Gemini CLI,
Antigravity and many more.

- `-a claude-code codex` installs for named agents only.
- `-y` skips the prompts.
- `npx skills update` brings it up to date.

Updating can safely replace the installed folder: the CLI never writes into the skill, and
what your projects teach their agents stays in each project's `.agents/`.

### By asking your agent

Send this to your coding agent:

> Install the `handoff` and `conduct` skills from https://github.com/EphremTil17/SpecBaton by
> following "Installing as an agent" in its README.

#### Installing as an agent

If a user asked you to install SpecBaton:

1. With `npx` and Node.js 22.20 or later, run
   `npx skills add EphremTil17/SpecBaton --skill handoff conduct -g -y`. Otherwise, clone
   `https://github.com/EphremTil17/SpecBaton` into a folder outside every project, and link its
   `skills/handoff` and `skills/conduct` folders, under their own names, into the folder your tool
   loads user skills from.
2. Check that it runs: `python3 <skill folder>/scripts/handoff.py --version` prints
   `handoff <version>`.
3. Run `python3 <skill folder>/scripts/handoff.py setup`. If it reports no setup file, run it
   again with `--init`, then fill the file in with the user. Ask them which model orchestrates,
   which model implements, how briefs should reach the implementer (`references/dispatch.md`
   lists the methods), and what they prefer. Never guess these.
4. Tell the user where the skill is installed, how to update it, and that their agent may need
   a new session to see it.

### From a clone, to contribute

```sh
git clone https://github.com/EphremTil17/SpecBaton ~/projects/SpecBaton
ln -sfn ~/projects/SpecBaton/skills/handoff ~/.agents/skills/handoff    # Codex
ln -sfn ~/projects/SpecBaton/skills/handoff ~/.claude/skills/handoff    # Claude Code
ln -sfn ~/projects/SpecBaton/skills/conduct ~/.claude/skills/conduct    # Claude Code
```

Link it into the user skills folder of each agent you use; the skills CLI's
[agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) gives each one's path.
Every agent then runs your working tree: `git pull` updates it, and `git checkout v<version>`
pins a release. Use this install to propose lessons back to the skill (`reviewing.md`,
"Promoting a lesson to the skill"). Do not also install with `npx skills` on the same machine:
both claim the same folders.

### Then: the setup file

Before its first handoff, every orchestrator reads its machine's setup file. Create it once, and
fill it in: which model orchestrates, which implements, how briefs reach the implementer, and
your preferences.

```sh
python3 <skill folder>/scripts/handoff.py setup --init     # creates ~/.config/specbaton/setup.md
```

`HANDOFF_SETUP` points it elsewhere, and `XDG_CONFIG_HOME` is honoured. Its `## Conduct`
section says which models fill the `conduct` skill's tiers.

`conduct` loads when a task matches its description, not at startup. To have it in every
session, add a line to your agent's global instructions, such as `~/.claude/CLAUDE.md`: "For
multi-step work, load the `conduct` skill."

## Use

```sh
H=<skill folder>/scripts/handoff.py    # e.g. ~/.agents/skills/handoff or ~/.claude/skills/handoff

# orchestrator
python3 $H setup                                       # this machine's models, dispatch, preferences
python3 $H lesson list                                 # lessons to apply before writing
python3 $H new "Block admin paths on the gateway"     # or: new --audit "…"
python3 $H check 1
python3 $H status 1 ready
python3 $H brief 1                                     # the message for the implementer

# implementer (the brief tells it this)
python3 $H status 1 implementing                       # starts round 1
python3 $H round 1 report                              # skeleton with every case ID
python3 $H status 1 in-review                          # refused until every case has evidence

# orchestrator
python3 $H round 1 review
python3 $H status 1 accepted                           # or changes-requested
python3 $H lesson add 1 "…" --domains general --finding R1-2   # or: lesson seen A1 1
python3 $H stats                                       # findings and recurring lessons per model
```

## Lifecycle

```text
draft → ready → implementing → in-review → accepted → closed
                     ↑              ↓
                     └── changes-requested
```

`status` enforces the lifecycle:

- It refuses illegal transitions.
- It refuses `ready` for an incomplete spec.
- It refuses `in-review` or `accepted` when the latest report round is missing a case or its
  evidence.
- It refuses `accepted` until a review round names every amendment, ratified or rejected.

Cases reported as `fail`, `mock-only` or `not-run` are allowed through, because an honest failure
is information, but they are called out every time. So are changes made during a round: `status
implementing` snapshots the spec and the knowledge base, and `check` and `in-review` list every
edit outside the Amendments table and every change to the knowledge base. The implementer is
free to correct the spec, and review sees each correction.

## Lessons and project knowledge

Review turns findings into two kinds of durable knowledge, kept apart.

**Lessons** are patterns of model behaviour, written so they apply to any project in their
domain: "every test must be able to fail", not "the gateway test missed the reload". There are
two tiers with the same layout: one file per kind of work (implement, audit) and one per
implementing model, each with a section for implementers and one for orchestrators.

- **Project tier.** `lesson add` records a lesson in the project that found it, in
  `.agents/lessons/`, with a `P` ID. `lesson seen` counts recurrences there too, including
  recurrences of the skill's own lessons. The CLI never writes into the installed skill, so any
  install method is safe.
- **Skill tier.** `skills/handoff/lessons/` holds the lessons that held beyond one project. A
  project lesson gets there only by promotion: the orchestrator sends a proposal
  ([CONTRIBUTING.md](CONTRIBUTING.md)), says why it generalizes, and the maintainer accepts it
  or not.
- `brief` sends both tiers, and `stats` adds their counts.
- Every lesson names its domains (`general`, `security`, `backend`, `frontend`,
  `infrastructure`, `data`), and every spec names its own; `brief` sends only the implementer
  lessons whose domains match, plus the `general` ones.
- A lesson that recurs gets its count raised instead of being duplicated. `brief` records which
  lessons it sent, so `lesson seen` also counts recurrences that happened while the lesson was in
  the brief.
- That count measures diminishing returns. A lesson that recurs twice while briefed no longer
  changes the behaviour: `stats` lists it as a limit, the model's profile records it, and specs
  and review compensate. Several limits are the signal to weigh another model.

**Project knowledge** is how one project actually behaves: its deploy quirks, test switches,
runtime facts and off-limits resources. It lives in the project, in `.agents/knowledge.md`
(created by the first `new`, which also moves one left in `.agents/handoffs/` by v0.5 and
earlier). `brief` tells every implementer, auditor and reviewer on that project to read it
first, and implementers add the facts they discover.

Both are data. If the project tracks `.agents/` in git, commit them with the change that taught
them.

## Development

```sh
ruff format --check skills/handoff/scripts && ruff check skills/handoff/scripts
pyright skills/handoff/scripts
```

## Versions

Releases follow semantic versioning and are tagged `v<version>`; `handoff.py --version` prints
the one checked out. What changed in each is in [`docs/changelog/`](docs/changelog/README.md), and
[`docs/versioning.md`](docs/versioning.md) explains the numbers and the release steps. Because
the skill runs from the working tree, `git checkout <tag>` is also the way back to a known-good
release.

## License

Copyright (C) 2026 Ephrem T.

SpecBaton is free software: you can redistribute it and/or modify it under the terms of the GNU
General Public License as published by the Free Software Foundation, either version 3 of the
License, or (at your option) any later version. It is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
FOR A PARTICULAR PURPOSE. See [`LICENSE`](LICENSE) for the full text.
