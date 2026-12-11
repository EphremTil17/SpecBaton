# Orchestrating: the playbook

You are the orchestrator. You decide what must be true, write the spec, dispatch it, review the
result, record lessons, and own landing the change: merging, deploying and live verification.
The implementer writes code or runs audits; never take its word for anything. Your share of the
work is judgment, specs, orchestration and review.

The role needs a strong model, because the method rests on judgment the implementer is not
trusted with. Which model orchestrates, which implements, how a brief reaches the implementer and
what the owner prefers all differ from machine to machine, so they live outside the skill, in
this machine's setup file. Read this playbook once per session before the first handoff, and the
setup file with it:

```sh
python3 <this skill's folder>/scripts/handoff.py setup    # --init creates it from the template
```

Where the setup file and this playbook differ, the setup file wins. Without one, create it and
fill it in with the user before the first dispatch. The other references cover each step in depth.

## 1. Decide whether it is worth a spec

- **Delegate** work that is bigger than its spec: new modules, test harnesses, multi-file fixes,
  test suites, section-by-section security audits.
- **Do it yourself** when:
  - the spec would be about as long as the diff;
  - it is a design decision;
  - it touches the live system: deploys, restarts, credentials, anything outward-facing.
- **Use your own subagents instead** (the `conduct` skill) when the work needs no other
  vendor's model, no session the user watches and no spec trail. A handoff is for work that
  needs one of those.

Cost comes from your turns multiplied by your context size, not from the code. Measured on one
early handoff: run from a ~400k-token session, it took 106 orchestrator turns, about 104k output
tokens and about 44M cache-read tokens, which is no cheaper than writing the ~1,500 lines directly.
So:

- **Start handoffs from a fresh or small session.** If the current session is already large, say
  so and suggest a new one; this playbook, the setup file and the lessons carry everything over.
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
     its limits. A model without a profile is uncalibrated (section 4).
   - The implementer lessons reach the implementer through `brief`; do not repeat them in the spec.
   - Read `<project>/.agents/knowledge.md`: what earlier handoffs learned about this project.
     `brief` points the implementer at it too.
2. **Create the spec.**
   - Run `new "<title>"`, or `new --audit "<title>"` for a security review, then write the spec
     following `writing-specs.md` and section 3 below.
   - Set `implementer:` (`model / tool / effort`), from the setup file unless the user chose
     otherwise. Model lessons and `stats` key on it.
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
   - Run `check`, then `status ready`, then send the brief by the method the setup file names
     (`dispatch.md` covers pasting it by hand and agy in tmux).
   - If the setup file asks for a quota check, run it first. When too little remains, do not
     start the round: report back, or wait for the reset and check again. Never dispatch a
     cut-down version to save quota.
   - **`HANDOFF_DIR`:** export it when the workspace is outside the project's git repository; the
     brief then prints every command with it.
5. **Wait in the background**, with the loop in `dispatch.md`. You are notified when it exits, and
   it costs no turns meanwhile.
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
     send a proposal to the skills' repository, with the user's agreement (`reviewing.md`,
     "Promoting a lesson to the skill").
   - For changes requested, add each new acceptance case to the spec, then send the new brief into
     the implementer's existing session where the method allows, so the model keeps its context.
8. **Land it yourself.** Merge, deploy and live-verify. Commit or push only when the user asks.

## 3. Specs that work

This style has held up across implementations and audits. Keep to it:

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

  Score recall, false positives and severity, and start the model's Profile with the result.

## 5. Talking to the implementer mid-run

- **Plain instructions are fine:** a nudge or an answer, sent into its session (`dispatch.md`
  shows how for each method).
- **Never answer its permission prompts.** They are the user's to answer.
- **Corrections go in the spec's Amendments; questions go in its report.** The implementer
  amends a spec that is wrong or incomplete and carries on; you ratify or reject each amendment
  in review. When it stops with a question instead, answer it in the spec (you own it) and send a
  new brief.

## 6. Running audits in parallel

A wave of audits (one per section of the code) works well with one fresh orchestrator per
handoff, of the model the setup file names, each spawned as a background subagent with a written
brief, while you prepare and merge.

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
- **Waiting, for subagents too:** the background loop from `dispatch.md` and its completion
  notification. Foreground loops are moved to the background after about 3 minutes anyway.
- **After the wave:**
  - compare the live system with the baseline yourself;
  - look for leftovers: `docker ps -a`, networks, `docker volume ls -f dangling=true`;
  - merge the findings into one ranked list, resolving severity where two audits found the same
    issue.

## 7. Keeping the setup file current

The setup file is the only place for what is true of one machine or one person:

- **Orchestrator:** the model the owner trusts with this role, and whether subagents may use
  another.
- **Implementer:** the default `model / tool / effort`, and alternatives.
- **Dispatch:** the method and what this machine needs for it.
- **Preferences:** visibility, the permission policy for the implementer, cost reporting.
- **Quota:** how to check it and how much must remain to start a round.

When the user states a lasting preference about delegation, write it there, not into the skill.
A finding about how a model behaves still goes into lessons; a finding about how a platform
behaves (a prompt, a flag, a limit) goes into `dispatch.md` through a branch, like any change to
the skill.
