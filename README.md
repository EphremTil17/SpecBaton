# SpecBaton

Spec-driven delegation between coding agents. One agent decides what must be true, another does
the work, and neither takes the other's word for it. The baton is a folder of three Markdown files.

SpecBaton ships as one agent skill, `handoff`, made of instructions, templates, accumulated
lessons, and a small standard-library Python CLI. The roles are:

- **Orchestrator:** Claude Opus. It writes the spec, dispatches it, reviews the evidence, records
  lessons, and lands the change.
- **Implementer:** any agent that can read Markdown and run a shell command, such as Antigravity
  (`agy`), Codex, Claude Code, Cursor or OpenCode. The default is Gemini 4 Hydrogen High in `agy`.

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
skills/handoff/                  the skill; ~/.agents/skills/handoff links here
  SKILL.md                       entry point: roles, lifecycle, commands, rules
  references/
    orchestrating.md             the orchestrator's playbook: start here as Claude Opus
    writing-specs.md             how to write a spec the implementer cannot misread
    dispatch.md                  getting the brief to the implementer (manual, agy in tmux)
    implementing.md              the implementer's guide
    reviewing.md                 review, severity, finding categories, lessons
  resources/                     templates: spec, audit spec, report and review rounds, knowledge base
  lessons/                       lessons promoted from projects, per kind of work and per model,
    implement.md  audit.md       by domain; the CLI only reads them
    models/<model>.md            per-model lessons and profile
  scripts/handoff.py             the CLI (Python 3.10+, standard library only)
  examples/                      a complete spec from a real review cycle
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

The skill's home on this machine is `~/.agents/skills/handoff`, a link to this repository. Codex
and Antigravity read it directly, and a watcher links it into Claude Code.

```sh
ln -sfn ~/projects/SpecBaton/skills/handoff ~/.agents/skills/handoff
```

On another machine, clone the repository and link (or copy) `skills/handoff` to wherever its agents
read skills. The only runtime requirements are Python 3.10+ and git.

## Use

```sh
H=~/.agents/skills/handoff/scripts/handoff.py

# orchestrator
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
  project lesson gets there only by promotion: the orchestrator proposes it on a branch of this
  repository, says why it generalizes, and the maintainer merges it or not.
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
