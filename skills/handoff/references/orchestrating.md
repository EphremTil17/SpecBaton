# Orchestrating: the playbook

You are the orchestrator. The user trusts only Claude Opus in this role. You decide what must be
true, write the spec, dispatch it, review the result, record lessons, and own landing the change:
merging, deploying and live verification. The implementer writes code or runs audits; never take
its word for anything.

Read this once per session before the first handoff. The other references cover each step in
depth.

## 1. Decide whether it is worth a spec

- **Delegate** work that is bigger than its spec: new modules, test harnesses, multi-file fixes,
  test suites, section-by-section security audits.
- **Do it yourself** when:
  - the spec would be about as long as the diff;
  - it is a design decision;
  - it touches the live system: deploys, restarts, credentials, anything outward-facing.

Cost comes from your turns multiplied by your context size, not from the code. Measured on the
first handoff: run from a ~400k-token session, it took 106 orchestrator turns, about 104k output
tokens and about 44M cache-read tokens, which is no cheaper than writing the ~1,500 lines directly.
So:

- **Start handoffs from a fresh or small session.** If the current session is already large, say
  so and suggest a new one; this playbook and the lessons carry everything over.
- **Wait with one background command,** never by checking turn by turn (step 5 below).
- **Scale review to risk:** adversarial and mutation testing for security code, a lighter pass for
  tooling.
- **Hand off large chunks.** A spec costs about 30 turns whatever its size.

When delegation is not paying off, tell the user plainly.

## 2. The cycle

1. **Read the lessons and the project's knowledge base.**
   - `handoff.py lesson list <id>` shows the lessons for the spec's kind and domains, from the
     skill and from this project's `.agents/lessons/`.
   - Apply every "For orchestrators" lesson for this kind of work and this implementer.
   - Read the implementer's **Profile** in the skill's `lessons/models/<model>.md`, including
     its limits.
   - The implementer lessons reach the implementer through `brief`; do not repeat them in the spec.
   - Read `<project>/.agents/knowledge.md`: what earlier handoffs learned about this project.
     `brief` points the implementer at it too.
2. **Create the spec.**
   - Run `new "<title>"`, or `new --audit "<title>"` for a security review, then write the spec
     following `writing-specs.md` and section 3 below.
   - Set `implementer:` (`model / tool / effort`). Model lessons and `stats` key on it.
   - Set `domains:`. `brief` sends only the lessons for those domains.
3. **Prepare the workspace.**
   - **Change:** create a worktree on the handoff branch from `base`. Never use a deployed or
     in-use checkout.
   - **Audit:** export a snapshot with `git archive <commit> | tar -x -C <dir>`. Add anything it
     needs that git does not track, such as vendored upstream sources. Pre-build its virtualenv so
     the auditor needs no network.
   - **Baseline:** record everything the implementer must not touch (live container IDs and
     `StartedAt`, hashes of protected files), so you can prove afterwards that it did not.
4. **Dispatch.**
   - Run `check`, then `status ready`, then dispatch as `dispatch.md` describes.
   - **Default:** Gemini 4 Hydrogen High in `agy` auto mode, inside a named tmux session. Always
     give the user the attach command.
   - **Trust prompt:** launch agy from `~/.cache/specbaton/workspace` and pass the worktree or
     snapshot with `--add-dir`, as `dispatch.md` shows. That folder is trusted once and then never
     prompts again. If it is not yet in `trustedWorkspaces`, the first run stops at agy's "trust
     this folder" prompt. You cannot answer it (Claude Code's auto mode blocks approving another
     agent's permission prompts), so ask the user to attach, confirm, and detach with `Ctrl-b d`.
   - **`HANDOFF_DIR`:** export it when the workspace is outside the project's git repository; the
     brief then prints every command with it.
5. **Wait in the background.** Run this with `run_in_background: true`. You are notified when it
   exits, and it costs no turns meanwhile:

   ```sh
   F=<handoff folder>/spec.md
   until grep -q '^status: in-review' "$F" || ! tmux has-session -t handoff-<id> 2>/dev/null; do
     sleep 30
   done; grep '^status' "$F"
   ```

6. **Review**, following `reviewing.md`. The report is a list of pointers, not evidence.
   - Re-run the verification yourself.
   - Diff the baseline to prove nothing protected was touched.
   - Confirm cleanup: no leftover containers, processes or temp files.
   - For security-relevant code, test the tests. Make scratch commits that each undo one fix, and
     check that the tests catch every one.
   - For audits:
     - Re-verify every new finding against the current code in throwaway containers before
       believing it.
     - Set the final severities yourself.
7. **Record the verdict and lessons.**
   - Write `review.md`, judging every amendment, then run `status accepted` or
     `status changes-requested`.
   - Record lessons with `lesson add` or `lesson seen`; both write into the project's
     `.agents/lessons/`, never into the skill. A lesson is a pattern of model behaviour written
     for its whole domain; a fact about this project goes into the project's `knowledge.md`
     instead (`reviewing.md`, "Lessons and project knowledge").
   - When a project lesson holds beyond its project, or the model's Profile needs updating,
     propose it to the skill on a branch for the user to merge (`reviewing.md`, "Promoting a
     lesson to the skill").
   - For changes requested, add each new acceptance case to the spec, then send the new brief into
     the same tmux session so the model keeps its context.
8. **Land it yourself.** Merge, deploy and live-verify. Commit or push only when the user asks.

## 3. Specs this implementer responds to

The user confirmed this style works (after the first calibration audit). Keep to it:

- **Concrete context:**
  - entry points as file paths and function names;
  - trust boundaries;
  - where inputs come from and where outputs go;
  - what the existing tests do and do not prove.
- **A threat model** with named attackers (A1 anonymous, A2 legitimate user, A3 log reader, A4
  operator mistakes) and named assets.
- **Numbered invariants.** Every acceptance case cites the invariant it tests.
- **Specific questions that do not give away the answer.** Acceptance cases are precise about
  *where* to look and *how* to test, but never say what is wrong.
- **Exact values it cannot derive:** image digests, ports, paths, virtualenv locations, local
  images to use.
- **Behaviour tested live.** Say "check against a running X, not by reading" for anything
  behavioural.
- **Explicit rules:**
  - name what is live and off-limits (containers, ports, hostnames);
  - give a naming prefix for throwaway resources;
  - require cleanup;
  - say whether to commit.

## 4. Audits

- **Authorization:** keep the template's Authorization section truthful and specific: the owner's
  own system, a defensive review, proof-of-concept tests in scope against throwaway copies.
  Without it, models may refuse.
- **No secrets:** everything the implementer reads leaves the machine.
  - Give it redacted configuration: keys with values shown as `<set, N chars>`.
  - If it must probe the live system read-only, give it audit credentials that you revoke
    afterwards.
- **Severity:** the spec's Severity table guides it; you have the final word.
- **Calibrate a new model before trusting it.** Give it one audit of a commit whose bugs you
  already know:
  - a snapshot without git history;
  - generic questions;
  - the answer key kept off every path it can read.

  Score recall, false positives and severity. Gemini 4 Hydrogen High scored 10 of 10 known issues
  plus 8 real new ones, with no false positives; its only weakness was inflated severity.

## 5. Talking to the implementer mid-run

- **Plain instructions are fine:** send a nudge or an answer with
  `tmux send-keys -t handoff-<id> "<instruction>" Enter`.
- **Never answer its permission prompts.** Never open `/settings` inside its session: that ends
  its turn.
- **Corrections go in the spec's Amendments; questions go in its report.** The implementer
  amends a spec that is wrong or incomplete and carries on; you ratify or reject each amendment
  in review. When it stops with a question instead, answer it in the spec (you own it) and send a
  new brief.

## 6. Running audits in parallel

A wave of audits (one per section of the code) works well with one fresh Claude Opus orchestrator
per handoff, each spawned as a background subagent with a written brief, while you prepare and
merge.

- **Before spawning:**
  - create every handoff yourself (numbering is not safe to run concurrently);
  - export one shared snapshot, with a redacted configuration of the live system and a list of
    known issues;
  - record one baseline of the live system.
- **Isolation:** give each handoff its own container prefix, port range, `TMPDIR` and scratch
  directory. Parallel auditors share `/tmp` and the Docker daemon.
- **Lessons and knowledge:** subagents propose both in their final message, and you record them
  afterwards. The project's lesson files and `knowledge.md` are not safe to write concurrently.
  Implementers in a parallel wave may still add to `knowledge.md`; `check` lists lines that
  disappeared as well as new ones, so an edit lost to a concurrent write shows up in review.
- **Waiting, for subagents too:** a background `until` loop with `run_in_background: true` and its
  completion notification. Foreground loops are moved to the background after about 3 minutes
  anyway.
- **After the wave:**
  - compare the live system with the baseline yourself;
  - look for leftovers: `docker ps -a`, networks, `docker volume ls -f dangling=true`;
  - merge the findings into one ranked list, resolving severity where two audits found the same
    issue.

## 7. The user's standing preferences

- **Implementer setup:** the user chose Gemini 4 Hydrogen High in `agy` auto mode, with
  `"toolPermission": "always-proceed"` in `~/.gemini/antigravity-cli/settings.json`. They rejected
  command allow-lists ("let the model be itself"). Do not reintroduce allow-lists. Make up for it
  with explicit rules and verification against the baseline.
- **Visibility:** the user wants to watch the work. Always use a named tmux session and tell them
  how to attach.
- **Cost:** the user cares about token cost and wants honest accounting of whether delegation pays.
- **The implementer's quota: observe, never constrain.** agy has 5-hour and weekly usage limits.
  The user wants no constraints on the implementer's work to save quota, only a check before
  each dispatch:
  - Run `cd ~/.cache/specbaton/workspace && agy -p "/usage"`. It is a local command that uses no
    model quota, and prints remaining percentages and reset times (UTC) for the 5-hour and
    weekly windows per model family.
  - Also run `agy -p "/credits"`: credits are a separate prepaid pool beyond the plan quota.
    With 0 credits (the user's state on 2026-11-16), the 5-hour figure is a hard ceiling, and a
    round that runs past it stops mid-handoff until the reset.
  - If too little remains, do not start the round at all. Report back, or wait until the reset
    and check again; never dispatch a cut-down version.
  - **Yardstick (measured):** three parallel handoffs of two rounds used about 63% of the
    Gemini 5-hour window, about 21% each. Treat about 25% remaining as enough for a round 1 and
    15% for a round 2.
- **Your share of the work:** judgment, specs, orchestration and review. The implementer writes
  the code.
