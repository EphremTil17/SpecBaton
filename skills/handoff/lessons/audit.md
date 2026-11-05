# Lessons: audit

Patterns of model behaviour that review found in audit handoffs, written so they apply to any
project in their domains. `brief` sends an implementer the lessons in "For implementers" whose
domains match the spec's `domains:` (`general` ones go to every audit handoff); orchestrators read
both sections before writing a spec. A lesson seen again gets its count raised, not a duplicate,
and a recurrence in a handoff whose brief carried the lesson is counted as "while briefed": a
lesson that keeps recurring while briefed is a limit of the model.

Facts about one project are not lessons: they go in that project's knowledge base
(`.agents/handoffs/knowledge.md`).

Merged on 2026-11-16, when lessons became domain-level: none.

## For implementers

- **A1** [domains: general] [seen 5: StremioGuard#0002/R1-1, StremioGuard#0003, StremioGuard#0004, StremioGuard#0005, StremioGuard#0006] Rate severity by the realistic exploit path and the spec's Severity table: name the attacker, what they must already have, and the asset. A precondition that already grants control (write access to owner-only state, a host shell) caps a finding at low; a weakened control that is still infeasible to exploit online is medium at most.
- **A4** [domains: general] [seen 1: StremioGuard#0003] Never call project functions or commands that create their own resources or reach the live system; reproduce their steps by hand under your own prefix, isolated from the network.
- **A5** [domains: general] [seen 1: StremioGuard#0006/R1-1] State a fact about code, configuration or a real dependency only with evidence: quote file:line, read the rendered configuration or a running instance (not your own harness), and inspect real output as raw bytes. Otherwise label it plausible.
- **A6** [domains: general] [seen 1: StremioGuard#0006/R1-4] Follow every fault to its end state under the real supervisor (service manager, fail-safe, next start or boot), and trace whether a production entry point reaches it with attacker input; report that end state, not the first exception.
- **A7** [domains: general] [seen 1: StremioGuard#0003] A timeout is not evidence: find its cause (missing tool, DNS, crash) before calling anything plausible.
- **A8** [domains: general] [seen 1: StremioGuard#0006/R2-1] Keep temporary files in your own scratch directory and remove only what you created, by exact name (including volumes an image declares); never sweep a shared directory by glob or timestamp.
- **A9** [domains: general] [seen 1: StremioGuard#0004] Use exactly the artifact versions the spec lists (image digests, package versions): a newer local copy under the same name is a different artifact.
- **A10** [domains: general] [seen 1: StremioGuard#0006] One finding per root cause; never bundle claims of different validity into one finding.

## For orchestrators

- **A2** [domains: general] [seen 1: StremioGuard#0002/R1-2] Export an audit snapshot from version control (no history, no later fixes), then check what it omits: untracked or ignored directories such as vendored sources must be shipped alongside it, or the auditor has to improvise.
- **A3** [domains: general] [seen 1: StremioGuard#0002] For a calibration audit, keep the answer key off every path the auditor can read, ask generic questions that do not point at the known issues, and in the review score recall, false positives and severity, then re-verify every new finding against the current code.
- **A11** [domains: general] [seen 1: StremioGuard#0006] For snapshot audits, give the environment the tools need (handoff directory, TMPDIR, runtime directories) and exact cleanup paths in the Rules of engagement, and list the skill's own path as an allowed exception.
- **A12** [domains: general] [seen 1: StremioGuard#0003] When a case asks the auditor to run something the rules restrict, say in the case itself how to run it safely.
- **A13** [domains: security] [seen 1: StremioGuard#0006] For every external service the code depends on, ask for ordinary failure modes (accept-and-stall, blackhole, malformed or non-UTF-8 output) against the real client, not only hostile answers.
- **A14** [domains: security, infrastructure] [seen 1: StremioGuard#0004] For a network-boundary audit, ask about reachability in both directions, including neighbouring workloads on the same host or container runtime.
- **A15** [domains: general] [seen 1: StremioGuard#0005] Re-verify every claim about a real dependency's behaviour yourself, whatever its severity; ask the auditor to leave its harness runnable with the resource prefix as a variable so review can reuse it.
- **A16** [domains: general] [seen 1: StremioGuard#0004] Parallel audits share temporary space and the container runtime: give each its own TMPDIR and resource prefix, and afterwards check for anonymous leftovers such as dangling volumes.
- **A17** [domains: security, infrastructure] [seen 1: StremioGuard#0004] When auditing a kill switch or firewall, ask for bypasses below the filter (raw or packet sockets, an alternate resolver, another interface), not only the filtered paths.
- **A18** [domains: security, backend] [seen 1: StremioGuard#0004] To prove which routes a gateway lets through, enumerate routes from the real application itself (its router or API schema), wrap it to report the matched route, and drive requests through the real gateway.
- **A19** [domains: security] [seen 1: StremioGuard#0005/F-2] Ask where every secret can surface, not only the obvious sink: every log (rotated files, tracebacks that dump variables, each proxy hop's access log), error messages, URLs and query strings, process arguments and environment dumps.
