# Reviewing a handoff (orchestrator or an independent reviewer)

The report tells you where to look; it is not evidence that anything works. Review the diff and
re-run what matters yourself.

## Procedure

1. **Reconstruct intent from the spec,** not from the report: invariants, decisions, cases.
2. **Read the diff in full,** on the handoff branch: `git diff <base>...<branch>`. For a later round,
   read only what changed since the last reviewed commit.
3. **Re-run the verification commands.** A different result from the report is itself a finding.
4. **Try to break it beyond the listed cases.** Apply the lenses in `writing-specs.md` to the code
   as written: encodings the tests skipped, the dependency failing, the second and hundredth run,
   the crash between two steps, recovery paths that silently undo a safety decision. Test against
   the real dependency when the claim depends on it (real parser, throwaway container, real
   upstream source). Disprove your own hypotheses too: a suspicion you could not reproduce is not
   a finding.
5. **Check the report's honesty.** Cases marked `pass` with mock-only evidence, deviations not
   listed, claims in docs or comments that the code does not back.
6. **Check what the diff touched outside Scope,** and whether the work happened in the right place
   (branch and worktree, not a deployed checkout).
7. **Mutation-test security fixes:** undo one fix at a time in a scratch worktree and check that
   the kill names the test aimed at that fix. Run it twice, with the default suite alone and with
   the opt-in suites: a guard covered only by an opt-in test looks fine in the combined run.
   A mutated copy put first on `PYTHONPATH` reaches child processes too, but not tests that read
   `<repo>/src` directly; mutate in place in the scratch worktree, or label those survivors as
   harness artifacts. Set `PYTHONDONTWRITEBYTECODE=1` so stale bytecode cannot mask a mutant.

A battery of your own, written before dispatch and run once on the base to see it fail, gives an
independent pass/fail list for review at little cost (0011). Stop long opt-in runs through their
task or by exact PID, never with `pkill -f` on a pattern: it can kill your own shell and skip the
fixtures' cleanup (0008).

## Findings

Classify by invariant impact and likelihood, not by diff size:

| Severity | Meaning |
| :-- | :-- |
| blocking | a safety, security or data invariant can be violated on a realistic path |
| high | a promised behaviour or fallback does not work for a supported case |
| medium | recovery, observability or an edge case is materially impaired; the main invariant holds |
| low | clarity, diagnostics, test precision; no current behavioural defect |

Each finding states the failing path, the invariant or case it violates, the evidence (command and
output, or file and line), and the smallest safe fix. Do not manufacture findings; "accepted" is a
valid outcome.

Give every finding one **Category**, so `handoff stats` can show where each implementer (and the
orchestrator) keeps failing:

| Category | Meaning |
| :-- | :-- |
| `missed-bypass` | the listed case passes, a variant of it does not (encoding, alternate route) |
| `regression` | something that worked before no longer does |
| `overclaimed` | the report claims more than the evidence shows |
| `wrong-boundary` | tested with a mock where the real dependency was required |
| `scope` | changed something outside Scope, or skipped part of it |
| `wrong-place` | worked outside the handoff branch or worktree |
| `spec-misread` | did something the spec does not say |
| `defect` | an ordinary bug not covered by the categories above |
| `spec-gap` | the spec itself was wrong or missing a case; charged to the orchestrator |

For every finding the spec should have caught, add an acceptance case to the spec (next free
`AC-n`, kind `regression` or `adversarial`) before sending the next round, and also count it as
`spec-gap` when no reasonable implementer could have known.

## Verdict

- Findings remain: `handoff status <id> changes-requested`, then send `handoff brief <id>` again.
  The brief tells the implementer to address the latest review. Do not run `handoff check`
  between adding the new acceptance cases and the next report: it fails because the last report
  does not cover them yet.
- No findings: `handoff status <id> accepted`. Merging, deploying and verifying the result on the
  live system are separate steps the orchestrator or the human performs; record them in the review
  round's notes, then `handoff status <id> closed`.

## Lessons

Lessons turn review findings into instructions every later implementer receives in its brief.
They are global: they live in the skill's `lessons/` folder, not in the project.

After the findings, decide for each one:

1. **Would it recur on a different handoff?** If it is a one-off, write `Lesson: none`.
2. **Is it already a lesson?** Run `lesson list <id>`. If so, `lesson seen <lesson-id> <id>
   --finding R1-2`; do not add a duplicate.
3. **Otherwise add it**, phrased as a one-line instruction:
   - `lesson add <id> "…" --finding R1-2` for implementer behaviour in this kind of work
     (implement or audit, taken from the spec);
   - `--for orchestrator` for spec gaps: what the next spec must say;
   - `--model` only for behaviour specific to the implementing model, to its file in
     `lessons/models/`. Keep that file's **Profile** section current too: strengths, weaknesses,
     setup notes.

Also read the report's "Lessons proposed": adopt the good ones, in your own words.

A lesson already in the brief that still recurs is a limit of the model, not a slip. `stats`
lists recurring lessons; several of them for one model are the signal to change models, not to
add more lessons. Keep each section to about 25 lessons by merging and retiring old ones, so
briefs stay short.

## Audit reviews

- Re-verify every finding rated medium or higher yourself, in your own throwaway resources, and
  every claim about how a real dependency behaves (Postgres, systemd, Compose, a parser), whatever
  its severity: those claims were wrong more often than any other kind.
- Set the final severity yourself; note where it differs from the auditor's.
- Issues you find that the auditor missed go under their own heading as `O-n`, with the same
  fields as a finding. They are findings about the system; if the spec asked about that area, the
  miss is also a `missed-bypass` against the implementer.
