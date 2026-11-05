# Lessons: implement

Patterns of model behaviour that review found in implementation handoffs, written so they apply to
any project in their domains. `brief` sends an implementer the lessons in "For implementers" whose
domains match the spec's `domains:` (`general` ones go to every implementation handoff);
orchestrators read both sections before writing a spec. A lesson seen again gets its count raised,
not a duplicate, and a recurrence in a handoff whose brief carried the lesson is counted as "while
briefed": a lesson that keeps recurring while briefed is a limit of the model.

Facts about one project are not lessons: they go in that project's knowledge base
(`.agents/handoffs/knowledge.md`).

Merged on 2026-11-16, when lessons became domain-level: I32 into I3; I10, I23 into I9; I19 into
I7.

## For implementers

- **I3** [domains: backend, infrastructure] [seen 3: StremioGuard#0007/R1-1, StremioGuard#0007/R2-1, StremioGuard#0015/report] A deadline is a bound only if it stops the work it bounds in every phase (connect, handshake, body, child process) and raises one timeout type throughout; prove afterwards that no thread, descriptor or process outlives it.
- **I4** [domains: general] [seen 1: StremioGuard#0007/R1-2] When a budget, counter or window skips some samples, test an alternating pattern (bad, good, bad, good) for longer than the budget: accounting that only counts consecutive failures never fills under flapping.
- **I9** [domains: general] [seen 5: StremioGuard#0009, StremioGuard#0014/R1-5, StremioGuard#0010/R1-1, StremioGuard#0011, StremioGuard#0014/R1-3] Every test must be able to fail. Give a guarded branch input that only that branch catches, built from real bytes; pre-seed content the code would never write before asserting 'unchanged'; give a no-leak or no-hang check a positive control in the same harness that does show the leak; and run anything that can block under a bounded wait, so a regression fails instead of hanging.
- **I13** [domains: general] [seen 4: StremioGuard#0008/R1-1, StremioGuard#0011, StremioGuard#0014/R1-4, StremioGuard#0012/R1-2] Cover every guard's positive trigger and its wiring in the default suite, not only its error paths or the decision table it reads: a guard proven only in an opt-in suite escapes every default run and every mutation check.
- **I11** [domains: backend] [seen 1: StremioGuard#0010] When line endings or separators matter, read and write files as bytes or with newline translation off: text-mode reads silently normalize a lone carriage return (Python's read_text turns \r into \n).
- **I12** [domains: infrastructure] [seen 1: StremioGuard#0008] Say which property an isolated test environment proves: on an isolated network a path is unreachable by construction, so the test shows nothing about the same path on the production network.
- **I24** [domains: backend, security] [seen 1: StremioGuard#0014/R1-1] A parser that must never raise on hostile input needs a deep-nesting case: recursion limits raise outside the usual parse-error types (Python's json raises RecursionError, not ValueError).

## For orchestrators

- **I1** [domains: general] [seen 1: StremioGuard#0001] When the implementer's workspace lacks generated or deployed state, give the exact values it needs (versions, digests, ports, paths) in the spec instead of pointing at a live system.
- **I2** [domains: general] [seen 1: StremioGuard#0001/R1-1] Say explicitly in the spec whether and how to commit (local commits on the branch, never push); implementers will not guess.
- **I5** [domains: general] [seen 1: StremioGuard#0007/R1-3] For worst-case duration, specify both an all-timeouts model and a slow-success model (every call takes its full bound, then answers): a timed-out call often skips later ones and under-counts. When a Decision changes how a budget accumulates, require an alternating-pattern case.
- **I6** [domains: general] [seen 1: StremioGuard#0007] Give the implementer a short TMPDIR: Unix socket paths are limited to about 108 bytes, and temporary paths under a long scratch directory break socket tests.
- **I7** [domains: general] [seen 2: StremioGuard#0007, StremioGuard#0010] In mutation testing, check that each mutant really disables the mechanism and that its kill names the test aimed at that fix: a mutant that leaves the check in place, or an unrelated flaky test, fakes the result.
- **I8** [domains: general] [seen 1: StremioGuard#0007/R2-1] Test a bound on the path the defaults use (TLS when production uses TLS, the real client and scheme): a fix proven on a simpler path can miss a wrapper the default path adds.
- **I14** [domains: general] [seen 2: StremioGuard#0010, StremioGuard#0014/R1-2] When a fix widens a refusal, trace where the refusal can now fire relative to side effects and to every caller, teardown included, and require the check before the first write.
- **I15** [domains: infrastructure] [seen 1: StremioGuard#0009] When code under test creates real resources (containers, networks, services), prescribe a wrapper that forces an isolation prefix and no network, so the implementer can exercise production functions inside the rules.
- **I16** [domains: general] [seen 1: StremioGuard#0009] Scope a shared opt-in test switch to the handoff's own test files in every verification command: set for the whole suite, it runs other work's expensive or environment-touching tests.
- **I17** [domains: infrastructure] [seen 1: StremioGuard#0008] Verify a dependency's lock or interlock across isolation boundaries before relying on it: a lock keyed on a PID or another namespace-local resource cannot see a holder in another container.
- **I18** [domains: security] [seen 1: StremioGuard#0009] When an enforcement layer replaces a structural check, prove it against the real upstream code path that would violate it (unmodified source, real image, stubbed data), not only a synthetic case.
- **I20** [domains: infrastructure] [seen 2: StremioGuard#0011, StremioGuard#0013/O-1] Name who proves that the deploy command applies the change to what is running, by observing the content inside the running process or container: re-rendered configuration is not reloaded configuration, and a rewritten bind-mounted file does not recreate its container.
- **I21** [domains: general] [seen 2: StremioGuard#0008, StremioGuard#0014/landing] When parallel handoffs land together, list their cross-branch interactions (a format one changes that another's tests assert, an interface one extends that another's fakes implement) and run every opt-in suite on the merged tree.
- **I22** [domains: general] [seen 1: StremioGuard#0011] A safety or pre-deploy check that passes on empty input proves nothing: assert the count it inspected, and resolve paths from the live root, not the working copy.
- **I25** [domains: general] [seen 1: StremioGuard#0013/R1-1] Test an unknown dependency state (a failed query, a timeout) through every caller, including the lenient one: a strict caller turns a wrong 'not running' into the same error and hides the bug.
- **I26** [domains: infrastructure, security] [seen 1: StremioGuard#0012/R1-1] Configuration renderers often read live environment and secret files implicitly: in tests and reviews, run them with every implicit input disabled, and prove with a sentinel that nothing live was read.
- **I27** [domains: infrastructure, security] [seen 1: StremioGuard#0012/verified] When dropping privileges (capabilities, read-only filesystems), prove restart and in-place reload paths, not only the first start, and check that the orchestration tool accepts the combination.
- **I28** [domains: general] [seen 1: StremioGuard#0013/R1-2] Documentation Decisions get copied almost verbatim into user docs: word them as precise guarantees and name where any fallback still applies.
- **I29** [domains: general] [seen 1: StremioGuard#0014/brief] Back every factual statement in a spec or brief with file:line or a command, including statements about earlier work, and re-verify your own brief like any audit claim.
- **I30** [domains: backend, infrastructure] [seen 1: StremioGuard#0015/verified] When a heartbeat or notification moves in front of a safety action, prove the send cannot block: a blocking send to a full queue hangs forever and takes the safety action with it.
- **I31** [domains: general] [seen 1: StremioGuard#0015/verified] When a spec moves an external call behind a new function, require one default-suite run with outside network blocked: tests that still mock the old function silently reach the real service.
