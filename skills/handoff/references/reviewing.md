# Reviewing a handoff (orchestrator or an independent reviewer)

The report tells you where to look; it is not evidence that anything works. Review the diff and
re-run what matters yourself.

## Procedure

1. **Reconstruct intent from the spec,** not from the report: invariants, decisions, cases, and
   the implementer's amendments. `handoff check <id>` lists every edit made during the round
   outside the Amendments table, and every change to the project's `knowledge.md`.
   - Ratify or reject each amendment: a ratified one stands as part of the spec; revert a
     rejected one, and record a rejected `override` as a finding too (`overclaimed` when its
     evidence did not hold).
   - Keep, fix or revert every other change the check lists.

   Write both in the review's "Amendments and round changes" section. `status accepted` refuses
   until every amendment is named in a review round.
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
   A fast recipe: one detached worktree per mutant, mutated in place, five at a time,
   each with its own short `TMPDIR`; 20 full-suite runs took about 7 minutes.
   For systemd claims, prefer transient `systemd-run --user` units under your prefix: they need
   no daemon-reload, unlike installing unit files.

A battery of your own, written before dispatch and run once on the base to see it fail, gives an
independent pass/fail list for review at little cost. Stop long opt-in runs through their
task or by exact PID, never with `pkill -f` on a pattern: it can kill your own shell and skip the
fixtures' cleanup.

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

## Lessons and project knowledge

A review produces two kinds of durable knowledge. Keep them apart: they live in different places
and serve different purposes.

| | Lessons | Project knowledge |
| :-- | :-- | :-- |
| What | how a model tends to behave in a domain | how this project actually behaves |
| Example | "every test must be able to fail" | "`start` does not restart a running watchdog" |
| Where | `<project>/.agents/lessons/`, promoted to the skill's `lessons/` | `<project>/.agents/knowledge.md` |
| Reaches | every handoff here; once promoted, every project in the same domains, via `brief` | every handoff in this project, via `brief` |

**Lessons.** Treat a lesson as an experiment on the model. For each finding:

1. **Is it about the model or about this project?** A wrong guess about how this project's
   deploy, test switch or dependency works is project knowledge: add it to `knowledge.md`, with
   the handoff number and a `file:line` or command. It is a lesson only if the same mistake
   would be likely in another project of the same domain.
2. **Is it already a lesson?** Run `lesson list <id>`: it shows the skill's lessons and this
   project's. If so, `lesson seen <lesson-id> <id> --finding R1-2`; never add a duplicate. `seen`
   detects on its own whether this handoff's brief carried the lesson (`brief` records what it
   sent) and counts that separately. A skill lesson's recurrence is counted in the project,
   under "Skill lessons seen here"; the CLI never writes the skill.
3. **Otherwise add it** with `lesson add <id> "…" --domains <list> --finding R1-2`. It lands in
   the project's `.agents/lessons/` with a `P` ID (`PI3`, `PA1`):
   - **Write the pattern, not the incident.** One sentence that would make sense in any project
     of the domain, plus at most a short generic example. No project names, commands, paths,
     ports or handoff numbers in the text, so it can be promoted as it is. Lessons keep only
     their counts; the finding's **Lesson** line in `review.md` records which lesson it added
     or saw (the command prints that line).
   - **Domains:** `general` for every handoff of its kind, otherwise one or more of `security`,
     `backend`, `frontend`, `infrastructure`, `data`. A spec's `domains:` decides which lessons
     its brief carries, so tag narrowly: a lesson in the wrong domain is noise in every brief.
   - `--for orchestrator` for spec gaps: what the next spec must say.
   - `--model` only for behaviour specific to one model, to the project's `lessons/models/`.
4. **Merge before you add.** When a finding is another facet of an existing lesson, widen that
   lesson's text and count it as seen; when two lessons describe one pattern, merge them and
   list the retired IDs on the file's "Merged …" line, so their numbers are never reused.

Also read the report's "Lessons proposed": adopt the good ones, in your own words, and move the
ones about the project into `knowledge.md`.

**Promoting a lesson to the skill.** A project lesson is a candidate. Promote it once it holds
beyond its project: it recurred in a second project, or you can argue why any project of its
domains would hit it. A lesson seen once in one project stays where it is.

- Never edit the installed skill: every agent on the machine runs it as it is, and a linked
  install makes an edit live at once.
- With the user's agreement, write a proposal of kind `lesson`, from the template in the
  `proposals/` folder of the skills' repository, <https://github.com/EphremTil17/SpecBaton>,
  following that folder's `README.md`: the lesson's text in your own words, its domains, its
  audience, the counts it has so far, and why it generalizes. Check that it names no project,
  path, host or handoff number: the repository is public.
- Send it as a pull request that adds the file, made in a fresh clone or fork; where the setup
  file names a local `proposals/` folder, write it there. Give the user the link or the file's
  name. The maintainer decides, adds the lesson under the next free skill ID and releases it;
  you never do.
- Once a release carries it, remove the lesson from the project file and record it on that
  file's "Promoted" line (`Promoted: PI3 as I33`), so it is not briefed twice and its number is
  never reused.

Recurrences under "Skill lessons seen here" are folded into the skill's counts the same way.
A change to the method itself (a guide, a template, a command) takes the same route.

**When a lesson stops helping.** The value of a lesson is that the mistake stops once the model
is told. `stats` shows each lesson's recurrences and how many happened while the lesson was in
the brief. A lesson that recurs twice or more while briefed has reached diminishing returns: the
model does it anyway. Record it as a limit in that model's **Profile**, compensate for it in
specs and review (ask for the specific case, mutation-test for it), and stop adding variants of
it. Several limits in one model are the signal to weigh a different model for that kind of work.
Keep the Profile current: strengths, weaknesses, limits, setup notes.

**Project knowledge.** Implementers add facts to `knowledge.md` themselves; `check` lists every
change made during the round, and you keep, fix or delete each. Add a fact yourself whenever the
auditor (who only proposes them) or you needed something about the project that the code does
not make obvious. Fix or delete facts that a change made false, in that same change.

## Audit reviews

- Re-verify every finding rated medium or higher yourself, in your own throwaway resources, and
  every claim about how a real dependency behaves (Postgres, systemd, Compose, a parser), whatever
  its severity: those claims were wrong more often than any other kind.
- Set the final severity yourself; note where it differs from the auditor's.
- Issues you find that the auditor missed go under their own heading as `O-n`, with the same
  fields as a finding. They are findings about the system; if the spec asked about that area, the
  miss is also a `missed-bypass` against the implementer.
