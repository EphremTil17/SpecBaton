# Dispatching a handoff to another agent

The handoff files are the protocol; how the brief reaches the other agent is interchangeable.
Record the agent in the spec's `implementer:` field (`model / tool / effort`) before dispatching,
so `handoff stats` can attribute review findings to it.

## Manual

Paste the output of `handoff brief <id>` into the other agent's chat (IDE extension, desktop app,
T3 Code, …). Use this when the human wants to drive the session.

## Antigravity CLI (`agy`), watched in tmux

Interactive, in auto mode, inside a named tmux session the human can attach to:

```sh
H=~/.agents/skills/handoff/scripts/handoff.py
cd <worktree>                                   # the orchestrator creates it first
tmux new-session -d -s handoff-<id> -x 200 -y 50 \
  "agy -i \"\$(python3 $H brief <id>)\" --model gemini-4-hydrogen-high --mode auto"
```

- Paths outside the workspace: agy asks before touching files outside the folder it started in.
  Pass each extra folder up front with `--add-dir`, typically the handoff folder (when the
  workspace is a snapshot or scratch folder) and the skill itself:
  `--add-dir "$(readlink -f ~/.agents/skills/handoff)"`.
- Watch: `tmux attach -t handoff-<id>` (read-only: `tmux attach -r -t handoff-<id>`; detach with
  `Ctrl-b d`). A new worktree triggers agy's one-time "trust this folder" prompt; confirm it there,
  or add the worktrees' parent folder to `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`.
- Done: the implementer sets `status: in-review`. The orchestrator waits for that in the spec
  frontmatter rather than for the session to exit (interactive sessions stay open).
- Next round: send the new brief into the same session so the model keeps its context:
  `tmux send-keys -t handoff-<id> "$(python3 $H brief <id>)" Enter`.
- Finish: `tmux kill-session -t handoff-<id>`.

Unattended alternative (no live view): `agy -p "<brief>" --model … --mode auto --output-format json`
returns a `conversation_id`; resume a later round with `--conversation <id>`.

Permissions (verified on agy 1.5.8):

- `--mode auto` alone still escalates every command outside a built-in safe list (`git status`,
  `git log`, `cat`, `head`, …); `rg`, `uv run`, `python3` and `docker` were all escalated. In
  interactive mode that is a prompt the human must answer; in print mode it is a denial that ends
  the run (empty response plus a `denied_actions` list).
- Setting `"toolPermission": "always-proceed"` in `~/.gemini/antigravity-cli/settings.json` (or via
  `/settings`) lets every tool call proceed without prompting, interactive and print mode alike.
  This is the setting for hands-off runs. It also means nothing stops a command that touches the
  live system, so keep the spec's rules explicit and verify them afterwards against a baseline.
- Narrower alternative: `permissions.allow` prefix rules (`command(git status)`); chained commands
  (`&&`, `;`, `$()`) do not ride along on an allowed prefix.
- Do not open `/settings` inside a working session: it ends the agent's turn and the session waits
  idle until it receives a new message.
