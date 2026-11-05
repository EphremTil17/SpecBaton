# Lessons: gemini-4-hydrogen-high

Curated by the orchestrator from review findings. `brief` shows the implementer section to
every implementer it applies to. A lesson seen again gets its count raised, not a duplicate.

## Profile

Strengths, weaknesses and setup notes, kept current by the orchestrator.

- **Record:** fifteen handoffs, all accepted; 0006 and 0008 to 0015 needed a second round, 0007 a
  third. 0015 (watchdog heartbeats, 13 cases) was its first handoff with no test-precision
  finding: every mutant was killed by its aimed test in round 1, and round 2 only fixed a stale
  docstring. It used about 12% of the Gemini 5-hour window for both rounds.
  - 0001 built a test lab, with no implementer findings.
  - 0002 was a calibration audit: 10 of 10 known issues plus 8 real new ones, with no false
    positives.
  - Wave 1 (0003 to 0006) audited four sections in 15 to 20 minutes each. It produced 3 high
    findings and about 14 medium ones that held up under re-verification.
  - 0007 was its first security fix: 18 acceptance cases across the watchdog, probes, the
    fail-safe and the units. Rounds took 20, 10 and 10 minutes. In round 1, 21 of 22 fixes were
    caught by their own tests when undone.
  - Wave 2 (0008 to 0011) ran four security fixes in parallel, each under its own Opus
    orchestrator. Round 1 took 17 to 65 minutes, round 2 4 to 15. Undone fixes were caught by
    their own tests (0008: 28 of 28 after round 2; 0009: 29 of 30 in round 1). All four landed
    together and deployed cleanly.
  - Wave 3 (0012 to 0014) fixed the remaining lows in parallel, again under Opus orchestrators.
    Round 1 took 20 to 42 minutes and round 2 3 to 40. Each handoff carried 15 to 20 cases and
    about 2,800 to 4,100 lines. Undone fixes were caught by their own tests (0013: 39 of 40 in
    round 1, 40 of 40 after round 2; 0012 and 0014: all after round 2).
- **Strengths:**
  - high recall and speed;
  - builds real harnesses rather than reasoning from reading: throwaway nginx, Postgres and
    gluetun containers, a fake `docker` on PATH, hostile images built offline, a notify-socket
    receiver, Node for page JavaScript;
  - clever tests that do not give the answer away;
  - honest about deviations, and cleans up after itself;
  - precise corrections when asked for a second round.
- **Weaknesses:**
  - **Severity inflation is a model limit.** It recurred in all five audits even with lesson A1 in
    the brief. Expect most "high" ratings to drop a level; the orchestrator always sets the final
    severity.
  - **It states facts it has not checked.** Bind addresses, unit settings, code branches and the
    behaviour of a real dependency, from memory or from its own harness. It has also re-parsed real
    output with its own parser. Re-verify every such claim (lessons A5 and A15).
  - **It stops early.** It reports the first exception rather than the end state under the
    supervisor, and shows a weakness by calling a function directly without tracing a production
    path to it (A6).
  - **It bundles claims of different validity** into one finding (A10).
  - **Rule slips, each declared afterwards:**
    - it called a project function that created a container with internet access (0003);
    - it swapped in a different image digest (0004);
    - it swept `/tmp` by timestamp and deleted other runs' temp folders (0006).
- **As an implementer (0007):**
  - It follows Decisions to the letter, including a loosely worded one that produced an
    unbounded retry loop. Word budget and accounting decisions precisely, and ask for
    alternating-pattern cases (I4, I5).
  - It proves a fix at the boundary the test names, not the one production uses. Its deadline
    fix passed over HTTP while the default URLs are HTTPS (I8). It repeated the same class of
    bug, a deadline that leaves work running, in two rounds (I3).
  - It added one unrequested silent fallback (R1-5). Read diffs for extras beyond Scope.
  - Its tests are real and mutation-resistant: it runs stub servers in child processes,
    measures descriptor counts and checks real images.
- **As an implementer (wave 2, 0008 to 0011):**
  - It followed Decisions literally and correctly, with no fallbacks and almost no extras (one
    harmless helper). No rule slips in four handoffs.
  - Its harnesses got stronger: real gluetun behind a throwaway OpenVPN server, a route oracle
    over Comet's real router, hostile images built offline, real Postgres and Comet over SCRAM.
    It found Python's universal-newline trap unprompted.
  - Its weakness is test precision, not logic. It tests exactly what the cases name:
    - a guard's positive trigger only in the opt-in suite (I13);
    - a decision map but not the code acting on it (I13);
    - a fail-closed input that another rule also caught (I9);
    - "unchanged" checks that could not fail (I10).

    Ask for discriminating inputs and wiring tests explicitly.
  - It repeated an unverified claim from outside its branch (another handoff's behaviour).
- **As an implementer (wave 3, 0012 to 0014):**
  - Same profile, no rule slips, complete cleanup, and agy took the brief first time in all three.
    Its two unrequested extras both enforced an invariant at the write side.
  - Test precision is still the weak spot, now a model limit: I13 recurred twice more with the
    lesson in the brief (a listener's bind address and two file modes covered only by opt-in
    tests), and I9 once. It also wrote a no-leak test that could not fail (no positive control),
    and FIFO tests that hang instead of failing.
  - Round 2 fixes are precise, and it now runs its own mutation checks when asked.
- **Limits** (lessons that stopped helping; compensate in spec and review, do not add variants):
  - **A1, severity inflation:** recurred in all five audits with the lesson in the brief. The
    orchestrator always sets the final severity.
  - **Being measured from 2026-11-16:** I13 (a guard covered only in an opt-in suite, seen 4
    times) and I9 (tests that cannot fail, seen 5 times). Both recurred while they sat outside
    the implementer's brief; they are now briefed to implementers, so `stats` will show whether
    telling the model works. Two recurrences while briefed make them limits.
- **Setup:**
  - Antigravity CLI (`agy -i … --mode auto`) in tmux, with `toolPermission: always-proceed`.
  - Trust is per exact folder. Launch from `~/.cache/specbaton/workspace` and pass work folders
    with `--add-dir`.
  - agy's shell has no `XDG_RUNTIME_DIR`; give it in the spec when user-systemd experiments are
    allowed.
  - Opening `/settings` inside a session ends the agent's turn.

## For implementers

## For orchestrators
