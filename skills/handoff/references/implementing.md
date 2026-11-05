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

- Change only what Scope allows. If the work cannot be done within it, stop and ask.
- Follow every Decision, even one you would have made differently. Write your disagreement under
  Questions in the report.
- Do not edit the spec beyond `status` and `round`. New cases come from the orchestrator.
- Write tests for the acceptance cases at the boundary the spec names. A mock may force a fault;
  it does not prove the real dependency behaves.
- Never deploy, restart services, push, or publish anything.

## Report

Append a round to `report.md` (`handoff round <id> report` adds the skeleton with every case).

- Every acceptance case, including ones added in earlier reviews, gets exactly one result:
  `pass`, `fail`, `mock-only` or `not-run`, with the command and the observed output.
- The verification table lists each command with its exit code and the line that matters
  (`617 passed`, `test is successful`), copied from the actual run.
- **Deviations** lists every place you departed from the spec, however small. "None." only if true.
- **Not verified** lists what you could not run and why (no Docker, no network, needs production).
- A failing case is reported as failing. A report that admits two failures is more useful than
  one that claims all passed and is wrong.

## Finish

Run `handoff check <id>` (it verifies the report covers every case), commit on the branch, then
`handoff status <id> in-review`.

## Lessons

The brief ends with lessons from earlier reviews. Follow them: each one is a mistake earlier
implementers made in this kind of work. The brief may also point you at the project's
`knowledge.md`: read it before you start, it holds facts about this project that earlier
handoffs needed.

If you learn something the next agent should know, write it in your report:

- under "Lessons proposed", a habit that would help in any project of this kind;
- under "Project knowledge proposed", a fact about this project that you had to discover.
