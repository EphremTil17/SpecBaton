# Lessons: gemini-4-hydrogen-high

Curated from review findings and changed only by promotion, through a proposal the maintainer
accepts; the CLI never writes this file. `brief` shows the implementer section to every implementer it
applies to.

## Profile

Strengths, weaknesses and setup notes, kept current by the orchestrator. Describe what the model
did, never the project it did it in: no project names, components, paths or handoff numbers.

- **Record:** sixteen handoffs, all accepted: six audits and ten implementations. They all come
  from one self-hosted project, so treat every rate below as a sample of one. One audit and eight
  implementations needed a second round, one implementation a third. Its latest implementation
  (13 cases) was its first with no test-precision finding: every mutant was killed by its aimed
  test in round 1, and round 2 only fixed a stale docstring. It used about 12% of the Gemini
  5-hour window for both rounds.
  - Its first handoff built a test lab, with no implementer findings.
  - A calibration audit: 10 of 10 known issues plus 8 real new ones, with no false positives.
  - A wave of four section audits ran in 15 to 20 minutes each. It produced 3 high findings and
    about 14 medium ones that held up under re-verification.
  - A whole-system audit (16 cases) took 33 minutes, for about 22% of the 5-hour window. Four
    real cross-component findings survived review; of four "high" ratings one stayed high,
    three findings repeated risks the project's docs accept, and one was a false bypass built
    from invented payloads.
  - Its first security fix carried 18 acceptance cases across a supervisor daemon, its health
    probes, its fail-safe and its service units. Rounds took 20, 10 and 10 minutes. In round 1,
    21 of 22 fixes were caught by their own tests when undone.
  - A second wave ran four security fixes in parallel, each under its own Claude Opus
    orchestrator. Round 1 took 17 to 65 minutes, round 2 4 to 15. Undone fixes were caught by
    their own tests (28 of 28 after round 2 in one; 29 of 30 in round 1 in another). All four
    landed together and deployed cleanly.
  - A third wave fixed the remaining lows in parallel, again under Claude Opus orchestrators.
    Round 1 took 20 to 42 minutes and round 2 3 to 40. Each handoff carried 15 to 20 cases and
    about 2,800 to 4,100 lines. Undone fixes were caught by their own tests (39 of 40 in round 1
    and 40 of 40 after round 2 in one; all after round 2 in the other two).
- **Strengths:**
  - high recall and speed;
  - builds real harnesses rather than reasoning from reading: throwaway reverse-proxy, database
    and VPN-client containers, a fake `docker` on PATH, hostile images built offline, a
    notify-socket receiver, Node for page JavaScript;
  - clever tests that do not give the answer away;
  - honest about deviations, and cleans up after itself;
  - precise corrections when asked for a second round.
- **Weaknesses:**
  - **Severity inflation is a model limit.** It showed up in all six audits, and in each of the
    five after lesson A1 was written it recurred with A1 in the brief. Expect most "high" ratings
    to drop a level; the orchestrator always sets the final severity.
  - **It states facts it has not checked.** Bind addresses, unit settings, code branches and the
    behaviour of a real dependency, from memory or from its own harness. It has also re-parsed real
    output with its own parser. Re-verify every such claim (lessons A5 and A15).
  - **It stops early.** It reports the first exception rather than the end state under the
    supervisor, and shows a weakness by calling a function directly without tracing a production
    path to it (A6).
  - **It bundles claims of different validity** into one finding (A10).
  - **Rule slips in audits, each declared afterwards:**
    - it called a project function that created a container with internet access;
    - it swapped in a different image digest;
    - it swept `/tmp` by timestamp and deleted other runs' temp folders.
- **As an implementer (first security fix):**
  - It follows Decisions to the letter, including a loosely worded one that produced an
    unbounded retry loop. Word budget and accounting decisions precisely, and ask for
    alternating-pattern cases (I4, I5).
  - It proves a fix at the boundary the test names, not the one production uses. Its deadline
    fix passed over HTTP while the default URLs are HTTPS (I8). It repeated the same class of
    bug, a deadline that leaves work running, in two rounds (I3).
  - It added one unrequested silent fallback. Read diffs for extras beyond Scope.
  - Its tests are real and mutation-resistant: it runs stub servers in child processes,
    measures descriptor counts and checks real images.
- **As an implementer (second wave, four parallel fixes):**
  - It followed Decisions literally and correctly, with no fallbacks and almost no extras (one
    harmless helper). No rule slips in four handoffs.
  - Its harnesses got stronger: a real VPN client behind a throwaway VPN server, a route oracle
    over the upstream application's real router, hostile images built offline, a real database
    and application talking over SCRAM. It found Python's universal-newline trap unprompted.
  - Its weakness is test precision, not logic. It tests exactly what the cases name:
    - a guard's positive trigger only in the opt-in suite (I13);
    - a decision map but not the code acting on it (I13);
    - a fail-closed input that another rule also caught (I9);
    - "unchanged" checks that could not fail (I9).

    Ask for discriminating inputs and wiring tests explicitly.
  - It repeated an unverified claim from outside its branch (another handoff's behaviour).
- **As an implementer (third wave, three parallel fixes):**
  - Same profile, no rule slips, complete cleanup, and agy took the brief first time in all three.
    Its two unrequested extras both enforced an invariant at the write side.
  - Test precision is still the weak spot: I13 recurred twice more (a listener's bind address
    and two file modes covered only by opt-in tests) and I9 once, although both specs cited those
    lessons by number. It also wrote a no-leak test that could not fail (no positive control),
    and FIFO tests that hang instead of failing.
  - Round 2 fixes are precise, and it now runs its own mutation checks when asked.
- **Limits** (lessons that stopped helping; compensate in spec and review, do not add variants):
  - **A1, severity inflation:** recurred in all five audits whose brief carried it. The
    orchestrator always sets the final severity.
  - **Being measured since v0.3.0:** I13 (a guard covered only in an opt-in suite, seen 4
    times) and I9 (tests that cannot fail, seen 5 times). Until then they were orchestrator
    lessons: specs applied them, some citing them by number, but the brief's lesson list did not
    carry them. They are now briefed to implementers, so `stats` will show whether telling the
    model directly works. Two recurrences while briefed make them limits.
  - **I9 is a limit** (two recurrences while briefed, in two handoffs of one project): checks
    whose wording promises more than they test. It also wrote laws that held by construction (a
    trace check that authorized whatever an action wrote). Review compensates: the orchestrator
    brings its own mutants, including one that writes a single stray record, and runs them against
    the gate the spec defines, not only against the aimed tests.
- **Setup:** every handoff above ran in the Antigravity CLI (`agy`). How to run it is in
  `references/dispatch.md`; which model and settings a machine uses is in its setup file.

## For implementers

## For orchestrators
