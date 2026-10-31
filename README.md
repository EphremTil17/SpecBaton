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
- findings that become new cases;
- lessons that reach every later implementer;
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
  resources/                     templates: spec, audit spec, report round, review round
  lessons/                       what review taught, per kind of work and per model
    implement.md  audit.md
    models/<model>.md            per-model lessons and profile
  scripts/handoff.py             the CLI (Python 3.10+, standard library only)
  examples/                      a complete spec from a real review cycle
```

In a project that uses it, every handoff is a folder under `.agents/handoffs/`:

```text
.agents/handoffs/0001-block-admin-paths/
  spec.md      orchestrator: the contract; frontmatter holds status, round, branch, base
  report.md    implementer: one "## Round N" per pass, evidence for every case
  review.md    orchestrator: one "## Round N" per review, findings and verdict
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
python3 $H lesson add 1 "…" --finding R1-2             # or: lesson seen A1 1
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

Cases reported as `fail`, `mock-only` or `not-run` are allowed through, because an honest failure
is information, but they are called out every time.

## Lessons

Review findings that would recur become one-line lessons in `skills/handoff/lessons/`, with one
file per kind of work and one per implementing model. Each file has a section for implementers
and one for orchestrators:

- `brief` appends the implementer lessons that apply, so every later implementer starts with them.
- The orchestrator reads its own lessons before writing a spec.
- A lesson that recurs gets its count raised instead of being duplicated.
- `stats` lists recurring lessons. A lesson that keeps recurring after it was briefed shows the
  model's limits, not a one-off slip.

Lessons are data: commit them with the change that taught them.

## Development

```sh
ruff format --check skills/handoff/scripts && ruff check skills/handoff/scripts
pyright skills/handoff/scripts
```
