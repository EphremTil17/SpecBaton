# Dispatching a handoff to another agent

The handoff files are the protocol; how the brief reaches the other agent is interchangeable.
This machine's setup file (`handoff setup`) says which implementer and which method to use.
Record the agent in the spec's `implementer:` field (`model / tool / effort`) before dispatching,
so `handoff stats` can attribute review findings to it.

Whatever the method, wait for the implementer without spending turns: run this in the
background (`run_in_background: true` in Claude Code) and act on its completion.

```sh
F=<handoff folder>/spec.md
until grep -q '^status: in-review' "$F"; do sleep 30; done; grep '^status' "$F"
```

## Manual

Paste the output of `handoff brief <id>` into the other agent's chat (IDE extension, desktop app,
T3 Code, …). Use this when the human wants to drive the session.

## Antigravity CLI (`agy`), watched in tmux

Interactive, in auto mode, inside a named tmux session the human can attach to:

```sh
SKILL=<this skill's folder>                         # the folder that holds SKILL.md
H=$SKILL/scripts/handoff.py
export HANDOFF_DIR=<project>/.agents/handoffs      # brief and the implementer's calls find it
cd ~/.cache/specbaton/workspace                     # the one folder agy trusts (see below)
tmux new-session -d -s handoff-<id> -x 200 -y 50 -e HANDOFF_DIR="$HANDOFF_DIR" \
  "agy -i \"\$(python3 $H brief <id>)\" --model <model> --mode auto \
   --add-dir <worktree or snapshot> --add-dir \"\$(dirname $HANDOFF_DIR)\" \
   --add-dir \"\$(readlink -f $SKILL)\""
```

**Start agy from one fixed folder.** agy's trust prompt is per exact folder: it is stored in
`trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`, and subfolders of a trusted
folder are not covered (verified). Folders passed with `--add-dir` never prompt. So always launch
from `~/.cache/specbaton/workspace`, which the user trusts once, and pass the worktree or snapshot
with `--add-dir`. The spec names the worktree's absolute path, so the implementer works there.
`tmux new-session` runs the command with the tmux server's environment, not the caller's, so an
exported `HANDOFF_DIR` is lost when a server is already running; pass it with `-e` as above.

The orchestrator cannot answer the trust prompt itself: an agent's permission mode usually blocks
approving another agent's prompts. Ask the user to attach, confirm, and detach with `Ctrl-b d`.

agy can drop the `-i` brief on any launch: after the user answers the trust prompt (verified on
agy 1.5.9), or when a "what's new" banner appears, even in a trusted folder (seen in three of four
launches in one wave). Within about 90 seconds, check that the spec shows `status: implementing`.
If the pane shows the banner, send Escape; if it shows an empty prompt, send the brief again as
described under "Next round". To check whether a folder is trusted, read `trustedWorkspaces`; do
not grep the tmux pane, because its scrollback keeps the old prompt text after it was answered.

- Paths outside the workspace: agy asks before touching files outside the folder it started in.
  Pass each extra folder up front with `--add-dir`: the project's `.agents/` folder, which holds
  the handoff folder and the `knowledge.md` the implementer adds to
  (`--add-dir "$(dirname "$HANDOFF_DIR")"`), and the skill itself, resolved through any link:
  `--add-dir "$(readlink -f "$SKILL")"`.
- Watch: `tmux attach -t handoff-<id>` (read-only: `tmux attach -r -t handoff-<id>`; detach with
  `Ctrl-b d`).
- Done: the implementer sets `status: in-review`. The orchestrator waits for that in the spec
  frontmatter rather than for the session to exit (interactive sessions stay open), and also stops
  waiting if the session dies:
  `until grep -q '^status: in-review' "$F" || ! tmux has-session -t handoff-<id> 2>/dev/null; do sleep 30; done`.
- Mid-run: a nudge or an answer is fine, sent like a brief (below). Never answer its permission
  prompts; they are the user's.
- Next round: send the new brief into the same session so the model keeps its context:
  flatten it to one line, send it literally, then press Enter, because newlines would submit it in
  pieces: `tmux send-keys -t handoff-<id> -l "$(python3 $H brief <id> | tr '\n' ' ')"` and then
  `tmux send-keys -t handoff-<id> Enter`. A message sent while agy is busy is queued until you press
  alt+m: `tmux send-keys -t handoff-<id> M-m`.
- Finish: `tmux kill-session -t handoff-<id>`.

Unattended alternative (no live view): `agy -p "<brief>" --model … --mode auto --output-format json`
returns a `conversation_id`; resume a later round with `--conversation <id>`.

Permissions (verified on agy 1.5.8). How much the implementer may run without asking is the
owner's decision, made by the owner and recorded in the setup file. Never change agy's permission
settings yourself, and never widen them to get a run through: when a run stalls on prompts, tell
the owner. What agy offers, from narrowest to widest:

- `--mode auto` alone still asks before every command outside a built-in safe list (`git status`,
  `git log`, `cat`, `head`, …); `rg`, `uv run`, `python3` and `docker` were all asked about. In
  interactive mode the human answers each prompt; in print mode it is a denial that ends the run
  (empty response plus a `denied_actions` list).
- `permissions.allow` prefix rules (`command(git status)`) admit the commands they name. Chained
  commands (`&&`, `;`, `$()`) do not ride along on an allowed prefix.
- agy's `toolPermission` setting has a value that asks about nothing. An owner who chooses it
  has no prompt left between the implementer and the machine: the spec's explicit rules, and
  your check against the baseline afterwards, are then the only safeguards, so apply both in
  full.

Whatever the setting, never open `/settings` inside the implementer's session: it ends the
agent's turn, and the session waits idle until it receives a new message.

Environment: agy's shell has no `XDG_RUNTIME_DIR`. Give it in the spec when user-systemd
experiments are allowed.

Quota: agy has 5-hour and weekly usage limits. Two local commands show what remains, without
using any model quota:

- `cd ~/.cache/specbaton/workspace && agy -p "/usage"` prints the remaining percentage and the
  reset time (UTC) of the 5-hour and weekly windows, per model family.
- `agy -p "/credits"` prints the prepaid credits, a separate pool beyond the plan quota. With no
  credits, the 5-hour window is a hard ceiling: a round that runs past it stops mid-handoff until
  the reset.

How much must remain to start a round is the owner's call, in the setup file.
