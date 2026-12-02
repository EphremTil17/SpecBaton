# Writing a handoff spec (orchestrator)

The implementer is capable and literal. It will make the listed cases pass and will not look
for the ones you forgot. A spec's quality is measured by how many review rounds it saves.

## Before writing

1. **Decide whether to delegate.** Delegate when the change is larger than its spec: many files,
   tests to write, mechanical breadth. Do it yourself when the spec would be nearly as long as the
   diff, when the work is a design decision, or when it needs live access to a running system.
2. **Build your own model first.** Read the code that matters. Name the persistent state, the
   external processes, the trust boundaries and the worst plausible outcome if this is wrong.
3. **Size it.** One handoff is one reviewable diff, roughly a few hundred lines. Split anything
   larger into handoffs that can be accepted independently.

## Section by section

**Goal.** The observable result, not the mechanism. "A token holder cannot reach `/admin` through
the gateway", not "add an nginx rule".

**Context.** Only what the implementer cannot see: why the change exists, findings from earlier
reviews, the files and functions that matter (`path:line`). Link; do not paste.

**Invariants.** What must never become true, written so a test can falsify it. Include the
failure-time version: "if the dependency is down, services stay stopped", not only "services stop".

**Decisions.** Everything already settled: chosen approach, rejected alternatives, user
preferences, compatibility constraints. An undecided question here becomes the implementer's
guess. If something is genuinely open, say so and say which answer to default to.

**Scope.** Files or modules it may change, files it must not touch (generated files, deployed
configuration, vendored code), and explicit non-goals so useful-looking extras do not ride along.

**Acceptance cases.** The core of the spec. Each case has a concrete input and an expected,
observable result. For every behaviour, write the normal case and then attack it:

| Lens | Ask | Example case |
| :-- | :-- | :-- |
| Encoding & normalization | Does a differently spelled input reach the same place? | `%61dmin`, `ADMIN`, `//admin`, `x/../admin`, trailing slash, Unicode |
| Boundaries | Is the check anchored? Does a near-miss still work? | `/administrator` must still pass when `/admin` is blocked |
| Dependency failure | What if the command fails, times out, returns garbage? | non-zero exit, empty output, timeout, malformed JSON |
| Time & repetition | First tick, tenth tick, a storm? | the same event 100 times: bounded logs, no duplicate side effects |
| State | Missing, empty, corrupt, unwritable, stale? | 0-byte marker file, read-only directory, file from an older version |
| Concurrency | Two writers, a crash between steps? | two commands at once; process killed after step 1 of 2 |
| Recovery | Does recovery undo a safety decision on its own? | restart after lockout must still be locked out |
| Secrets & logs | Can a secret reach a log, a URL, an error message? | token in path, query string, request line variants |
| Regression | What worked before that must keep working? | existing links, existing config files, existing CLI flags |

Mark each case's kind (normal, adversarial, failure, regression). A spec without at least one
adversarial or failure case does not pass `handoff check`.

**Verification.** Exact commands, and the boundary each one proves. A unit test with a mock proves
the decision logic, not that the dependency accepted the command. Where it matters, require a check
against the real thing: a throwaway container, the real config parser (`nginx -t`, `docker compose
config`), the real upstream source, a browser or Node run of generated JavaScript. Prefer checks the
project already has; when you invent one, consider adding it to the project so the next handoff
reuses it.

## Before marking it ready

- `handoff check <id>` passes.
- Every invariant has at least one case that would fail if the invariant broke.
- You could review the result using only this spec and the diff.
- Then `handoff status <id> ready` and send the output of `handoff brief <id>` to the implementer.

## Before you write

1. **Set `domains:`** in the frontmatter (`security`, `backend`, `frontend`, `infrastructure`,
   `data`; several are fine). It decides which lessons the brief carries, so name what the task
   really touches: a watchdog heartbeat fix is `backend, infrastructure`, not `security` because
   the project is.
2. **Read the lessons:** `lesson list <id>` shows the ones for those domains, from the skill and
   from this project. Apply every lesson under "For orchestrators". The implementer lessons
   reach the implementer through `brief`; do not repeat them in the spec.
3. **Read the project's `.agents/knowledge.md`.** The implementer is told to read it too, so do
   not copy it into the spec; but every fact your Decisions depend on must be one you have
   re-verified, and anything new you learn while writing the spec goes into it.
4. **Leave the Amendments table empty.** It belongs to the implementer: when your spec turns out
   wrong or incomplete, it records the correction there and carries on, and you judge each row
   in review. A spec that draws many amendments was written without enough of the code read.
