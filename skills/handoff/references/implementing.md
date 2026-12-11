# Implementing a handoff spec (implementer)

You received a `spec.md`. It is the whole contract: the orchestrator will judge your work against
its acceptance cases and the diff, not against your summary.

## Start

1. Read the entire spec, then the files its Context names.
2. Create the worktree and branch from the spec's frontmatter:
   ```sh
   git worktree add <path outside the deployed checkout> -b <branch> <base>
   ```
   If the branch already exists (a later round), reuse it. Never edit a checkout that is deployed
   or that someone is using.
3. Set `status: implementing` and increase `round` by one
   (`handoff status <id> implementing` does both).

## While working

- Change only what Scope allows.
- Follow every Decision, even one you would have made differently: preference is not a reason
  to amend.
- **When the spec is wrong or incomplete, amend it and carry on.** You have run the code; you
  will see what the orchestrator could not. Add a row to the spec's Amendments table:
  - `context`: a fact the spec missed;
  - `case`: a case the spec missed; add it to the Acceptance cases table under the next free
    AC id, name that id in the amendment, and report on it like any other case;
  - `override`: a case, invariant, Decision or Scope that is wrong (the code contradicts it, or
    it cannot be met). It proceeds, but the orchestrator ratifies or rejects it, so give the
    evidence: `file:line`, or a command and its output.
- Stop and ask under Questions instead when the answer is not yours to give: a design choice,
  anything that touches the live system, or work far outside Scope.
- Edit nothing else in the spec but `status` and `round`. Every other edit is listed for review.
- Write tests for the acceptance cases at the boundary the spec names. A mock may force a fault;
  it does not prove the real dependency behaves.
- Commit on the branch as you finish each part of the work, not only at the end (local commits;
  never push). If you are stopped mid-way, the commit log tells your successor what is done.
- Never deploy, restart services, push, or publish anything.

## Report

Append a round to `report.md` (`handoff round <id> report` adds the skeleton with every case).

- Every acceptance case, including ones added in earlier reviews, gets exactly one result:
  `pass`, `fail`, `mock-only` or `not-run`, with the command and the observed output.
- The verification table lists each command with its exit code and the line that matters
  (`617 passed`, `test is successful`), copied from the actual run.
- **Deviations** lists every place you departed from the spec, however small, including each
  amendment (AM-n). "None." only if true.
- **Not verified** lists what you could not run and why (no Docker, no network, needs production).
- A failing case is reported as failing. A report that admits two failures is more useful than
  one that claims all passed and is wrong.

## Finish

Run `handoff check <id>` (it verifies the report covers every case), commit on the branch, then
`handoff status <id> in-review`.

## Lessons

The brief ends with lessons from earlier reviews, from the skill and from this project. Follow
them: each one is a mistake earlier implementers made in this kind of work. The brief also
points you at the project's `.agents/knowledge.md`: read it before you start, it holds facts
about this project that earlier handoffs needed.

If you learn something the next agent should know:

- **A fact about this project** that you had to discover (how a command, test switch or
  dependency really behaves): add it to `knowledge.md` under its heading, one bullet with a
  `file:line` or command and the handoff number, and list it under "Project knowledge" in your
  report. In an audit, only propose it in the report.
- **A habit** that would help in any project of this kind: write it under "Lessons proposed".
  The orchestrator decides what becomes a lesson.
