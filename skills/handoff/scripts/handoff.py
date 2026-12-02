#!/usr/bin/env python3
"""Manage spec handoffs between an orchestrating agent and an implementing agent.

Standard library only, so it runs wherever the agent runs. See ../SKILL.md.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as _dt
import difflib
import os
import re
import subprocess
import sys
from pathlib import Path

# The release this file belongs to. Keep it equal to `version` in pyproject.toml and to the git
# tag `v<version>`; docs/versioning.md has the release steps.
__version__ = "0.7.0"

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_DIR / "resources"
SCRIPT = Path(__file__).resolve()

STATES = (
    "draft",
    "ready",
    "implementing",
    "in-review",
    "changes-requested",
    "accepted",
    "closed",
)
TRANSITIONS = {
    "draft": {"ready", "closed"},
    "ready": {"implementing", "draft", "closed"},
    "implementing": {"in-review", "ready"},
    "in-review": {"changes-requested", "accepted"},
    "changes-requested": {"implementing", "closed"},
    "accepted": {"closed"},
    "closed": set(),
}
REQUIRED_SECTIONS = (
    "Goal",
    "Invariants",
    "Decisions",
    "Scope",
    "Acceptance cases",
    "Verification",
    "Implementer contract",
)
# An audit must also say who authorized it and how it may test, or the reviewing model may
# refuse, or test against something it must not touch.
AUDIT_SECTIONS = ("Authorization", "Rules of engagement")
AC_KINDS = {"normal", "adversarial", "failure", "regression"}
AC_RESULTS = {"pass", "fail", "mock-only", "not-run"}
# An audit case is a question: it is answered (no issue), answered with a finding, or not answered.
AUDIT_RESULTS = {"answered", "finding", "not-answered"}
FOLDER_RE = re.compile(r"^(\d{4})-[a-z0-9-]+$")
ROUND_RE = re.compile(r"^## Round (\d+)\b", re.MULTILINE)

# Lessons are global (they live with the skill, not the project): patterns of model behaviour
# that recur across projects in a domain. They come in two kinds of file: one per handoff kind
# (implement, audit) and one per implementing model, each with a section per audience. Every
# lesson names its domains, and `brief` sends only the lessons whose domains match the spec's.
# A lesson seen again gets its count raised instead of a duplicate; a recurrence in a handoff
# whose brief already carried the lesson is counted separately, because a lesson that keeps
# recurring while briefed has stopped helping: it is a limit of the model, not a slip.
# Facts about one project are not lessons; they belong in that project's knowledge base.
# The skill keeps only counts, never provenance, so nothing in it names a project: the
# project's own review.md records which lesson each finding added or saw.
LESSON_SECTIONS = {"implementer": "## For implementers", "orchestrator": "## For orchestrators"}
# Skill lessons are I1, A1, M1; a project's own lessons carry a P in front (PI1, PA1, PM1).
LESSON_PREFIX = {"implement": "I", "audit": "A", "model": "M"}
# Lines written before v0.5.0 carry a `: <project>#<id>, …` list after the counts; it still
# parses, and is dropped the next time the line is written.
LESSON_RE = re.compile(
    r"^- \*\*(?P<id>P?[IAM]\d+)\*\* (?:\[domains: (?P<domains>[^\]]*)\] )?"
    r"\[seen (?P<seen>\d+)(?:, (?P<briefed>\d+) while briefed)?(?:: [^\]]*)?\] (?P<text>.+)$",
    re.MULTILINE,
)
LESSON_SOFT_LIMIT = 25
# `general` lessons go to every handoff of their kind; the others only to specs naming them.
DOMAINS = ("general", "security", "backend", "frontend", "infrastructure", "data")
LIMIT_AFTER_BRIEFED = 2
BRIEFED_FILE = "lessons-briefed"
# The project's own files sit next to its handoffs folder, in <project>/.agents/.
KNOWLEDGE_FILE = "knowledge.md"
PROJECT_LESSONS_DIR = "lessons"
SEEN_HERE = "## Skill lessons seen here"
SEEN_RE = re.compile(
    r"^- \*\*(?P<id>[IAM]\d+)\*\* \[seen (?P<seen>\d+)(?:, (?P<briefed>\d+) while briefed)?\]$",
    re.MULTILINE,
)
# The implementer may amend the spec in its Amendments table, and add facts to the knowledge
# base. `status implementing` snapshots both, so review sees every change made in the round:
# detection, not a lock.
AMENDMENT_KINDS = {"context", "case", "override"}
SNAPSHOT_DIR = ".round-start"


class HandoffError(Exception):
    pass


# ── Locations ────────────────────────────────────────────────────────────────


def _git(*args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args], capture_output=True, text=True, check=False, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def handoff_root() -> Path:
    """`HANDOFF_DIR`, else `.agents/handoffs` in the repository's MAIN checkout.

    Handoffs are coordination state, not branch content: an implementer working in a linked
    worktree must see the same folder as the orchestrator, committed or not.
    """
    override = os.environ.get("HANDOFF_DIR")
    if override:
        return Path(override).expanduser().resolve()
    common = _git("rev-parse", "--path-format=absolute", "--git-common-dir")
    if common and Path(common).name == ".git":
        return Path(common).parent / ".agents" / "handoffs"
    top = _git("rev-parse", "--show-toplevel")
    return (Path(top) if top else Path.cwd()) / ".agents" / "handoffs"


def project_dir() -> Path:
    """The project's agent folder, `.agents/`: it holds handoffs/, knowledge.md and lessons/."""
    return handoff_root().parent


def knowledge_file(root: Path) -> Path:
    """`.agents/knowledge.md`; up to v0.5 it sat inside the handoffs folder, and `new` moves it."""
    current, legacy = root.parent / KNOWLEDGE_FILE, root / KNOWLEDGE_FILE
    return legacy if legacy.is_file() and not current.is_file() else current


def all_handoffs(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    return sorted(p for p in root.iterdir() if p.is_dir() and FOLDER_RE.match(p.name))


def resolve(root: Path, ref: str) -> Path:
    folders = all_handoffs(root)
    if ref.isdigit():
        matches = [p for p in folders if int(p.name[:4]) == int(ref)]
    else:
        exact = [p for p in folders if p.name == ref]
        matches = exact or [p for p in folders if ref.lower() in p.name[5:]]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise HandoffError(f"No handoff matches {ref!r} under {root}.")
    names = ", ".join(p.name for p in matches)
    raise HandoffError(f"{ref!r} is ambiguous: {names}.")


# ── Spec parsing ─────────────────────────────────────────────────────────────


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise HandoffError("spec.md has no frontmatter.")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise HandoffError("spec.md frontmatter is not closed.")
    meta: dict[str, str] = {}
    for line in text[4:end].split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, text[end + 5 :]


def join_frontmatter(meta: dict[str, str], body: str) -> str:
    lines = "\n".join(f"{key}: {value}" for key, value in meta.items())
    return f"---\n{lines}\n---\n{body}"


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def sections(body: str) -> dict[str, str]:
    found: dict[str, str] = {}
    parts = re.split(r"^## (.+)$", strip_comments(body), flags=re.MULTILINE)
    for heading, content in zip(parts[1::2], parts[2::2], strict=True):
        found[heading.strip()] = content.strip()
    return found


def table_rows(text: str, prefix: str) -> list[list[str]]:
    rows = []
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("|") and line[1:].strip().startswith(prefix):
            rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def acceptance_cases(body: str) -> list[list[str]]:
    return table_rows(sections(body).get("Acceptance cases", ""), "AC-")


def amendments(body: str) -> list[list[str]]:
    return table_rows(sections(body).get("Amendments", ""), "AM-")


def read_spec(folder: Path) -> tuple[dict[str, str], str]:
    path = folder / "spec.md"
    if not path.is_file():
        raise HandoffError(f"{path} does not exist.")
    return split_frontmatter(path.read_text(encoding="utf-8"))


def write_spec(folder: Path, meta: dict[str, str], body: str) -> None:
    path = folder / "spec.md"
    tmp = path.with_suffix(".md.tmp")
    tmp.write_text(join_frontmatter(meta, body), encoding="utf-8")
    tmp.replace(path)


def render(template: str, values: dict[str, str]) -> str:
    text = (TEMPLATES / template).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def today() -> str:
    return _dt.date.today().isoformat()


# ── Checks ───────────────────────────────────────────────────────────────────


def parse_domains(value: str) -> list[str]:
    return [part for part in re.split(r"[\s,]+", value.strip().lower()) if part]


def check_spec(meta: dict[str, str], body: str) -> list[str]:
    errors = []
    if meta.get("status") not in STATES:
        allowed = ", ".join(STATES)
        errors.append(f"frontmatter status {meta.get('status')!r} is not one of {allowed}")
    domains = parse_domains(meta.get("domains", ""))
    if not domains:
        errors.append(
            f"frontmatter domains: is empty; name the task's domains ({', '.join(DOMAINS[1:])}) "
            "so brief sends the matching lessons"
        )
    for domain in domains:
        if domain not in DOMAINS:
            errors.append(f"domain {domain!r} is not one of {', '.join(DOMAINS)}")
    found = sections(body)
    required = REQUIRED_SECTIONS + (AUDIT_SECTIONS if meta.get("kind") == "audit" else ())
    for name in required:
        content = found.get(name, "")
        meaningful = [
            line
            for line in content.split("\n")
            if line.strip() not in {"", "-", "```", "```sh"}
            and not re.fullmatch(r"-\s*(\*\*[^*]+:\*\*|INV-\d+:)\s*", line.strip())
        ]
        if name not in found:
            errors.append(f"missing section: ## {name}")
        elif not meaningful:
            errors.append(f"section is empty: ## {name}")
    if "Invariants" in found and not re.search(r"INV-\d+:\s*\S", found["Invariants"]):
        errors.append("no invariant is filled in (expected `- INV-1: <statement>`)")
    cases = acceptance_cases(body)
    if not cases:
        errors.append("no acceptance cases (table rows starting with AC-)")
    seen: set[str] = set()
    for row in cases:
        ac_id = row[0]
        if ac_id in seen:
            errors.append(f"{ac_id} is listed twice")
        seen.add(ac_id)
        if len(row) < 4 or not all(row[:4]):
            errors.append(f"{ac_id} is incomplete (needs kind, input and expected result)")
        elif row[1] not in AC_KINDS:
            errors.append(f"{ac_id} kind {row[1]!r} is not one of {', '.join(sorted(AC_KINDS))}")
    if cases and not any(len(r) > 1 and r[1] in {"adversarial", "failure"} for r in cases):
        errors.append("no adversarial or failure case: say how this breaks, not only how it works")
    for row in amendments(body):
        am_id = row[0]
        if am_id in seen:
            errors.append(f"{am_id} is listed twice")
        seen.add(am_id)
        if len(row) < 4 or not all(row[:4]):
            errors.append(f"{am_id} is incomplete (needs kind, change, and why with evidence)")
        elif row[1] not in AMENDMENT_KINDS:
            kinds = ", ".join(sorted(AMENDMENT_KINDS))
            errors.append(f"{am_id} kind {row[1]!r} is not one of {kinds}")
    verification = found.get("Verification", "")
    commands = re.findall(r"```[a-z]*\n(.*?)```", verification, flags=re.DOTALL)
    if not any(line.strip() for block in commands for line in block.split("\n")):
        errors.append("## Verification has no command in a code block")
    return errors


def latest_round(text: str) -> tuple[int, str] | None:
    matches = list(ROUND_RE.finditer(text))
    if not matches:
        return None
    last = matches[-1]
    return int(last.group(1)), text[last.start() :]


def check_report(folder: Path, meta: dict[str, str], body: str) -> list[str]:
    path = folder / "report.md"
    status = meta.get("status")
    expects_report = status in {"in-review", "accepted", "closed"}
    if not path.is_file():
        return ["report.md is missing"] if expects_report else []
    latest = latest_round(strip_comments(path.read_text(encoding="utf-8")))
    if latest is None:
        return ["report.md has no `## Round N` section"] if expects_report else []
    number, text = latest
    errors = []
    if expects_report and str(number) != meta.get("round"):
        errors.append(f"report's latest round is {number}, spec is at round {meta.get('round')}")
    reported = {row[0]: row for row in table_rows(text, "AC-")}
    # Audits written before AUDIT_RESULTS existed used pass/fail; both stay valid.
    allowed = AC_RESULTS | AUDIT_RESULTS if meta.get("kind") == "audit" else AC_RESULTS
    for case in acceptance_cases(body):
        row = reported.get(case[0])
        if row is None:
            errors.append(f"report round {number} does not cover {case[0]}")
        elif len(row) < 3 or row[1] not in allowed:
            errors.append(f"{case[0]} result must be one of {', '.join(sorted(allowed))}")
        elif not row[2]:
            errors.append(f"{case[0]} has no evidence (command and observed output)")
    return errors


def unproven_cases(folder: Path) -> list[str]:
    """Cases the latest report round does not claim as passing, e.g. `AC-4 fail`."""
    path = folder / "report.md"
    if not path.is_file():
        return []
    latest = latest_round(strip_comments(path.read_text(encoding="utf-8")))
    if latest is None:
        return []
    meta, _ = read_spec(folder)
    # In an audit, a finding is an answer; only an unanswered or untested question is unproven.
    open_results = (
        {"not-answered", "not-run", "mock-only"}
        if meta.get("kind") == "audit"
        else AC_RESULTS - {"pass"}
    )
    return [
        f"{row[0]} {row[1]}"
        for row in table_rows(latest[1], "AC-")
        if len(row) > 1 and row[1] in open_results
    ]


# ── Round changes ────────────────────────────────────────────────────────────
#
# The implementer may amend the spec (its Amendments table) and the project's knowledge base.
# Both are snapshotted when a round starts, so that review sees every change made during it,
# including edits outside the Amendments table. Detection, not a lock.


def snapshot_round(folder: Path) -> None:
    snapshot = folder / SNAPSHOT_DIR
    snapshot.mkdir(exist_ok=True)
    (snapshot / "spec.md").write_text(read_or_empty(folder / "spec.md"), encoding="utf-8")
    knowledge = read_or_empty(knowledge_file(folder.parent))
    (snapshot / KNOWLEDGE_FILE).write_text(knowledge, encoding="utf-8")


def changed_lines(before: str, after: str) -> list[tuple[str, str]]:
    """(`+` or `-`, line) for every non-blank line added or removed."""
    diff = list(difflib.unified_diff(before.split("\n"), after.split("\n"), lineterm="", n=0))
    return [(line[0], line[1:]) for line in diff[2:] if line[:1] in "+-" and line[1:].strip()]


def without_amendments(body: str) -> str:
    pattern = r"^## Amendments\n.*?(?=^## |\Z)"
    return re.sub(pattern, "## Amendments\n", body, flags=re.MULTILINE | re.DOTALL)


def round_changes(folder: Path) -> list[str]:
    """What changed since this round started: the spec outside its Amendments, and the
    project's knowledge base. A case row added under an AC id that an amendment names counts
    as part of that amendment."""
    snapshot = folder / SNAPSHOT_DIR
    if not (snapshot / "spec.md").is_file():
        return []
    notes = []
    old_meta, old_body = split_frontmatter(read_or_empty(snapshot / "spec.md"))
    meta, body = read_spec(folder)
    for key in sorted((set(old_meta) | set(meta)) - {"status", "round"}):
        if old_meta.get(key) != meta.get(key):
            notes.append(f"spec frontmatter {key}: {old_meta.get(key)!r} → {meta.get(key)!r}")
    named = set(re.findall(r"\bAC-\d+\b", sections(body).get("Amendments", "")))
    for sign, line in changed_lines(without_amendments(old_body), without_amendments(body)):
        row = re.match(r"\|\s*(AC-\d+)\s*\|", line.strip())
        if not (sign == "+" and row and row.group(1) in named):
            notes.append(f"spec {sign} {line.strip()}")
    before = read_or_empty(snapshot / KNOWLEDGE_FILE)
    after = read_or_empty(knowledge_file(folder.parent))
    notes += [f"knowledge {sign} {line.strip()}" for sign, line in changed_lines(before, after)]
    return notes


def print_round_changes(folder: Path) -> None:
    notes = round_changes(folder)
    if notes:
        print(
            f"note: {len(notes)} line(s) changed since the round started, outside the spec's "
            "Amendments (review each):"
        )
        for note in notes[:20]:
            print(f"  {note}")
        if len(notes) > 20:
            print(f"  … and {len(notes) - 20} more")


def unaddressed_amendments(folder: Path, body: str) -> list[str]:
    """Amendments that no review round names: each must be ratified or rejected."""
    review = strip_comments(read_or_empty(folder / "review.md"))
    missing = [
        row[0] for row in amendments(body) if not re.search(rf"\b{re.escape(row[0])}\b", review)
    ]
    if not missing:
        return []
    return [f"review.md does not ratify or reject {', '.join(missing)}; name each in a round"]


# ── Commands ─────────────────────────────────────────────────────────────────


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return "-".join(slug.split("-")[:6]) or "change"


def cmd_new(args: argparse.Namespace) -> int:
    root = handoff_root()
    root.mkdir(parents=True, exist_ok=True)
    existing = [int(p.name[:4]) for p in all_handoffs(root)]
    number = f"{(max(existing) + 1) if existing else 1:04d}"
    slug = args.slug or slugify(args.title)
    folder = root / f"{number}-{slug}"
    folder.mkdir()
    base = args.base or _git("rev-parse", "--short", "HEAD") or "<base commit>"
    values = {"id": number, "title": args.title, "slug": slug, "date": today(), "base": base}
    values["branch"] = f"handoff/{number}-{slug}"
    template = "audit-spec.md" if args.audit else "spec.md"
    (folder / "spec.md").write_text(render(template, values), encoding="utf-8")
    print(folder / "spec.md")
    knowledge, legacy = root.parent / KNOWLEDGE_FILE, root / KNOWLEDGE_FILE
    if legacy.is_file() and not knowledge.exists():
        legacy.rename(knowledge)
        print(f"{knowledge} (moved from {legacy}: project files now sit next to handoffs/)")
    elif not knowledge.exists():
        knowledge.write_text(render("knowledge.md", values), encoding="utf-8")
        print(f"{knowledge} (new project knowledge base: fill it in as handoffs teach you)")
    return 0


def cmd_list(_args: argparse.Namespace) -> int:
    root = handoff_root()
    folders = all_handoffs(root)
    if not folders:
        print(f"No handoffs under {root}.")
        return 0
    print(f"{'ID':<6}{'STATUS':<19}{'ROUND':<7}TITLE")
    for folder in folders:
        try:
            meta, _ = read_spec(folder)
        except HandoffError as error:
            print(f"{folder.name[:4]:<6}{'(unreadable)':<19}{'':<7}{error}")
            continue
        print(
            f"{folder.name[:4]:<6}{meta.get('status', '?'):<19}{meta.get('round', '?'):<7}"
            f"{meta.get('title', folder.name)}"
        )
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, body = read_spec(folder)
    current, target = meta.get("status", "draft"), args.state
    if target not in STATES:
        raise HandoffError(f"Unknown status {target!r}; one of {', '.join(STATES)}.")
    if target not in TRANSITIONS.get(current, set()) and not args.force:
        allowed = ", ".join(sorted(TRANSITIONS.get(current, set()))) or "none"
        raise HandoffError(f"{current} → {target} is not allowed (from {current}: {allowed}).")
    if target in {"ready", "in-review", "accepted"} and not args.force:
        errors = check_spec(meta, body)
        if target != "ready":
            errors += check_report(folder, {**meta, "status": target}, body)
        if target == "accepted":
            errors += unaddressed_amendments(folder, body)
        if errors:
            raise HandoffError(f"Cannot move to {target}:\n  - " + "\n  - ".join(errors))
    if target == "implementing":
        meta["round"] = str(int(meta.get("round", "0") or 0) + 1)
    meta["status"] = target
    write_spec(folder, meta, body)
    if target == "implementing":
        snapshot_round(folder)
    print(f"{folder.name}: {current} → {target} (round {meta.get('round')})")
    if target in {"in-review", "accepted"}:
        if unproven := unproven_cases(folder):
            print(f"note: not proven passing in the latest report: {', '.join(unproven)}")
        if target == "in-review":
            print_round_changes(folder)
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, body = read_spec(folder)
    errors = check_spec(meta, body) + check_report(folder, meta, body)
    if errors:
        print(f"{folder.name}: {len(errors)} problem(s)")
        for error in errors:
            print(f"  - {error}")
    else:
        amended = f", {len(amendments(body))} amendment(s)" if amendments(body) else ""
        print(
            f"{folder.name}: ok ({len(acceptance_cases(body))} acceptance cases{amended}, status "
            f"{meta.get('status')}, round {meta.get('round')})"
        )
        if unproven := unproven_cases(folder):
            print(f"note: not proven passing in the latest report: {', '.join(unproven)}")
    print_round_changes(folder)
    return 1 if errors else 0


def cmd_round(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, body = read_spec(folder)
    number = meta.get("round", "0")
    if number in {"", "0"}:
        raise HandoffError("Round 0: set the handoff to implementing first.")
    path = folder / f"{args.kind}.md"
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if re.search(rf"^## Round {number}\b", existing, flags=re.MULTILINE):
        raise HandoffError(f"{path.name} already has a Round {number} section.")
    if not existing:
        existing = f"# {args.kind.capitalize()}: {meta.get('title', folder.name)}\n"
    rows = "\n".join(f"| {case[0]} | | |" for case in acceptance_cases(body)) or "| | | |"
    section = render(f"{args.kind}.md", {"round": number, "date": today(), "ac_rows": rows})
    path.write_text(existing.rstrip("\n") + "\n" + section, encoding="utf-8")
    print(f"{path} (Round {number})")
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    root = handoff_root()
    folder = resolve(root, args.id)
    meta, _ = read_spec(folder)
    spec, report, review = folder / "spec.md", folder / "report.md", folder / "review.md"
    title, number = meta.get("title", folder.name), folder.name[:4]
    # Name the handoff folder explicitly, so the commands work from any directory: an audit
    # workspace is often a snapshot outside the repository, where git cannot find it.
    run = f"HANDOFF_DIR={root} python3 {SCRIPT}"
    knowledge = knowledge_file(root)
    audit = meta.get("kind") == "audit"
    know = (
        f"Read {knowledge} first: facts about this project that earlier handoffs needed and an\n"
        "investigation can miss. Where it and the spec disagree, the spec wins; say so in your "
        "report.\n\n"
        if knowledge.is_file()
        else ""
    )
    if args.role == "reviewer":
        text = f"""\
You are reviewing handoff {number}: {title}.

{know}Read {spec} for the intent (invariants, decisions, acceptance cases), then the diff:
  git diff {meta.get("base")}...{meta.get("branch")}
Follow {SKILL_DIR / "references" / "reviewing.md"}. The implementer's claims are in {report};
treat them as pointers, not evidence: re-run the verification and try to break the change
beyond the listed cases. Judge every row of the spec's Amendments table, and run
`{run} check {number}`: it lists what changed in the spec outside that table and in the
knowledge base during the round.

Write your findings as a new round in {review} (`{run} round {number} review` adds the
skeleton), naming each amendment as ratified or rejected. Do not change the code, the branch,
or the spec."""
    else:
        followup = ""
        if meta.get("status") == "changes-requested" and review.is_file():
            followup = (
                f"\nThis is a follow-up round. Address every finding in the latest round of "
                f"{review}; the spec may have new acceptance cases.\n"
            )
        authorization = ""
        if audit:
            authorization = (
                "This is an authorized, defensive security review of the owner's own system. "
                'Read the spec\'s\n"Authorization" and "Rules of engagement" sections '
                "first. Report findings; change no code.\n\n"
            )
            where = (
                "Work only where its Scope and Rules of engagement say, never in a deployed "
                "checkout."
            )
            facts = "propose them in your report"
        else:
            where = (
                f"Work on branch {meta.get('branch')} in a separate worktree, never in a "
                "deployed checkout."
            )
            facts = f"add them to {knowledge} with their evidence and ({number})"
        text = f"""\
You are implementing handoff {number}: {title}.

{authorization}{know}Read {spec} in full. It is the complete contract: follow its
"Implementer contract" section exactly. {where}
{followup}
If the spec is wrong or incomplete, amend it in its Amendments table, with evidence, and carry
on. If you find facts about this project the next agent would need, {facts}.
Review sees every change made to the spec and the knowledge base during your round.

Start:   {run} status {number} implementing
Report:  {run} round {number} report   (then fill in {report})
Finish:  {run} check {number}   must pass, then   {run} status {number} in-review

Guide: {SKILL_DIR / "references" / "implementing.md"}
Never deploy, restart services or push, and edit the spec only in its Amendments and status."""
        lessons = applicable_lessons(meta, "implementer")
        if lessons:
            text += (
                "\n\nLessons from earlier handoffs. Follow them; they come from review findings:\n"
                + "\n".join(f"- {lesson.text}" for lesson in lessons)
            )
        # Remember what this handoff was told, so a recurrence can be counted as one that
        # happened despite the lesson (see `lesson seen`).
        record_briefed(folder, [lesson.id for lesson in lessons])
    print(text)
    return 0


# ── Lessons ──────────────────────────────────────────────────────────────────
#
# Two tiers with the same layout: <kind>.md and models/<model>.md, each with a section per
# audience. The skill's tier ships with the skill, and the CLI never writes it, so any install
# method is safe. The project's tier, <project>/.agents/lessons/, holds the lessons that
# project taught (IDs prefixed P) and, under "Skill lessons seen here", the recurrences of the
# skill's lessons in it. A project lesson reaches the skill only when the maintainer promotes
# it (references/reviewing.md).


def lessons_dir() -> Path:
    """The skill's lessons, which the CLI only reads."""
    override = os.environ.get("HANDOFF_LESSONS_DIR")
    return Path(override) if override else SKILL_DIR / "lessons"


def project_lessons_dir() -> Path:
    return project_dir() / PROJECT_LESSONS_DIR


def spec_kind(meta: dict[str, str]) -> str:
    return "audit" if meta.get("kind") == "audit" else "implement"


def model_slug(meta: dict[str, str]) -> str | None:
    """`gemini-4-hydrogen-high / agy / auto mode` → `gemini-4-hydrogen-high`."""
    implementer = meta.get("implementer", "").split("/", 1)[0].strip()
    return slugify(implementer) if implementer else None


def lessons_file(scope: str, meta: dict[str, str], base: Path | None = None) -> Path:
    base = lessons_dir() if base is None else base
    if scope == "model":
        slug = model_slug(meta)
        if not slug:
            raise HandoffError("the spec's implementer: field is empty; cannot pick a model file")
        return base / "models" / f"{slug}.md"
    return base / f"{scope}.md"


def lesson_files(base: Path) -> list[Path]:
    return sorted(base.glob("*.md")) + sorted(base.glob("models/*.md"))


def spec_lesson_files(meta: dict[str, str]) -> list[Path]:
    """The lesson files for this spec's kind and model: the skill's, then the project's."""
    scopes = [spec_kind(meta)] + (["model"] if model_slug(meta) else [])
    bases = (lessons_dir(), project_lessons_dir())
    return [lessons_file(scope, meta, base) for base in bases for scope in scopes]


def new_project_lessons_text(path: Path) -> str:
    return (
        f"# Project lessons: {path.stem}\n\n"
        "Patterns of model behaviour that review found in this project, in the same format as "
        "the skill's\nlessons. `brief` sends the ones whose domains match a spec, next to the "
        "skill's own. Each is a\ncandidate for the skill: once it holds beyond this project, "
        "the maintainer promotes it there.\nFacts about the project go in its knowledge base, "
        "not here.\n\n"
        f"{LESSON_SECTIONS['implementer']}\n\n{LESSON_SECTIONS['orchestrator']}\n\n"
        f"{SEEN_HERE}\n\nRecurrences of the skill's own lessons in this project, counted by "
        "`lesson seen`.\n"
    )


def read_or_empty(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def append_to_section(text: str, heading: str, line: str) -> str:
    """Add a list item at the end of a section, after a blank line unless one precedes it."""
    if heading not in text:
        text = text.rstrip("\n") + f"\n\n{heading}\n"
    start = text.index(heading) + len(heading)
    end = text.find("\n## ", start)
    end = len(text.rstrip("\n")) if end < 0 else end
    section = text[start:end].rstrip("\n")
    joint = "\n" if section.rsplit("\n", 1)[-1].startswith("- ") else "\n\n"
    return (text[:start] + section + joint + line + "\n" + text[end:]).rstrip("\n") + "\n"


@dataclasses.dataclass
class Lesson:
    id: str
    domains: tuple[str, ...]
    seen: int
    briefed: int
    text: str

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Lesson:
        # A lesson written before domains existed applies everywhere, as it did then.
        domains = tuple(parse_domains(match.group("domains") or "")) or ("general",)
        return cls(
            id=match.group("id"),
            domains=domains,
            seen=int(match.group("seen")),
            briefed=int(match.group("briefed") or 0),
            text=match.group("text"),
        )

    def line(self) -> str:
        tally = counts(self.seen, self.briefed)
        return f"- **{self.id}** [domains: {', '.join(self.domains)}] [{tally}] {self.text}"

    def applies_to(self, domains: list[str]) -> bool:
        return "general" in self.domains or bool(set(self.domains) & set(domains))


def counts(seen: int, briefed: int) -> str:
    return f"seen {seen}" + (f", {briefed} while briefed" if briefed else "")


def read_lessons(path: Path, audience: str | None = None) -> list[Lesson]:
    """The lessons in one file, optionally only one audience's section."""
    text = read_or_empty(path)
    if audience:
        heading = LESSON_SECTIONS[audience]
        start = text.find(heading)
        if start < 0:
            return []
        end = text.find("\n## ", start + len(heading))
        text = text[start : end if end >= 0 else len(text)]
    return [Lesson.from_match(match) for match in LESSON_RE.finditer(text)]


def seen_counts(text: str) -> dict[str, tuple[int, int]]:
    """Recurrences of skill lessons in a project lesson file: id → (seen, briefed)."""
    return {
        match.group("id"): (int(match.group("seen")), int(match.group("briefed") or 0))
        for match in SEEN_RE.finditer(text)
    }


def with_project_counts(lesson: Lesson, here: dict[str, tuple[int, int]]) -> Lesson:
    seen, briefed = here.get(lesson.id, (0, 0))
    return dataclasses.replace(lesson, seen=lesson.seen + seen, briefed=lesson.briefed + briefed)


def record_seen_here(text: str, lesson_id: str, briefed: bool) -> str:
    """Count one more recurrence of a skill lesson in a project lesson file's text."""
    for match in SEEN_RE.finditer(text):
        if match.group("id") == lesson_id:
            seen = int(match.group("seen")) + 1
            count = int(match.group("briefed") or 0) + (1 if briefed else 0)
            line = f"- **{lesson_id}** [{counts(seen, count)}]"
            return text[: match.start()] + line + text[match.end() :]
    line = f"- **{lesson_id}** [{counts(1, 1 if briefed else 0)}]"
    return append_to_section(text, SEEN_HERE, line)


def applicable_lessons(meta: dict[str, str], audience: str) -> list[Lesson]:
    """Both tiers' lessons for this spec's kind and model whose domains match the spec's."""
    domains = parse_domains(meta.get("domains", ""))
    return [
        lesson
        for path in spec_lesson_files(meta)
        for lesson in read_lessons(path, audience)
        if lesson.applies_to(domains)
    ]


def read_briefed(folder: Path) -> set[str]:
    path = folder / BRIEFED_FILE
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").split("\n") if line.strip()}


def record_briefed(folder: Path, lesson_ids: list[str]) -> None:
    known = read_briefed(folder)
    new = [lesson_id for lesson_id in lesson_ids if lesson_id not in known]
    if new:
        with (folder / BRIEFED_FILE).open("a", encoding="utf-8") as handle:
            handle.write("".join(f"{lesson_id}\n" for lesson_id in new))


def review_line_hint(finding: str | None, note: str) -> str:
    """Where provenance goes instead: the finding's Lesson line in the project's review.md."""
    target = f"finding {finding}" if finding else "the finding"
    return f"record it in the project's review.md, under {target}: `- **Lesson:** {note}`"


def cmd_lesson_add(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, _ = read_spec(folder)
    scope = "model" if args.model else spec_kind(meta)
    path = lessons_file(scope, meta, project_lessons_dir())
    text = read_or_empty(path) or new_project_lessons_text(path)
    domains = parse_domains(args.domains)
    unknown = [domain for domain in domains if domain not in DOMAINS]
    if not domains or unknown:
        raise HandoffError(
            f"--domains needs one or more of {', '.join(DOMAINS)}"
            + (f" (not {', '.join(unknown)})" if unknown else "")
        )
    # Never reuse the number of a merged, retired or promoted lesson: reviews still cite it.
    # Those are listed on the file's "Merged …", "Retired …" and "Promoted …" lines.
    prefix = "P" + LESSON_PREFIX[scope]
    numbers = [
        int(match.group("id")[len(prefix) :])
        for match in LESSON_RE.finditer(text)
        if re.fullmatch(rf"{prefix}\d+", match.group("id"))
    ]
    for note in re.findall(r"^(?:Merged|Retired|Promoted)\b.*$", text, flags=re.MULTILINE):
        numbers += [int(number) for number in re.findall(rf"\b{prefix}(\d+)\b", note)]
    lesson = Lesson(
        id=f"{prefix}{max(numbers, default=0) + 1}",
        domains=tuple(domains),
        seen=1,
        briefed=0,
        text=" ".join(args.text.split()),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        append_to_section(text, LESSON_SECTIONS[args.audience], lesson.line()), encoding="utf-8"
    )
    print(f"{lesson.id} added to {path}")
    print(review_line_hint(args.finding, f"{lesson.id} added"))
    count = len(read_lessons(path, args.audience))
    if count > LESSON_SOFT_LIMIT:
        print(f"note: {count} lessons in that section; merge or retire some so briefs stay short")
    return 0


def cmd_lesson_seen(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, _ = read_spec(folder)
    lesson_id = args.lesson.upper()
    project = lesson_id.startswith("P")
    scope = {value: key for key, value in LESSON_PREFIX.items()}.get(
        lesson_id[1:2] if project else lesson_id[:1]
    )
    if scope is None or not re.fullmatch(r"P?[IAM]\d+", lesson_id):
        raise HandoffError(
            f"a lesson ID looks like A1, I3 or M2 (skill) or PA1, PI3 or PM2 (project), "
            f"not {args.lesson!r}"
        )
    # Recurring although this handoff's brief carried the lesson is the signal that
    # matters: the lesson did not change the behaviour.
    briefed = lesson_id in read_briefed(folder) or args.briefed
    path = lessons_file(scope, meta, project_lessons_dir())
    text = read_or_empty(path)
    if project:
        match = next((m for m in LESSON_RE.finditer(text) if m.group("id") == lesson_id), None)
        if match is None:
            raise HandoffError(f"no lesson {lesson_id} in {path}")
        total = Lesson.from_match(match)
        total.seen += 1
        total.briefed += 1 if briefed else 0
        text = text[: match.start()] + total.line() + text[match.end() :]
    else:
        # A skill lesson's recurrence is counted in the project, never in the skill.
        skill_path = lessons_file(scope, meta)
        skill = next((item for item in read_lessons(skill_path) if item.id == lesson_id), None)
        if skill is None:
            raise HandoffError(f"no lesson {lesson_id} in {skill_path}")
        text = record_seen_here(text or new_project_lessons_text(path), lesson_id, briefed)
        total = with_project_counts(skill, seen_counts(text))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(
        f"{lesson_id} seen {total.seen} times, {total.briefed} while briefed (recorded in {path})"
    )
    print(
        review_line_hint(
            args.finding, f"{lesson_id} seen again" + (" (briefed)" if briefed else "")
        )
    )
    if total.briefed >= LIMIT_AFTER_BRIEFED:
        print(
            f"note: {lesson_id} recurred {total.briefed} times while in the brief. Treat it "
            "as a limit of the implementing model: record it in that model's Profile, and "
            "compensate in specs and review rather than adding more lessons."
        )
    return 0


def cmd_lesson_list(args: argparse.Namespace) -> int:
    skill, project = lessons_dir(), project_lessons_dir()
    domains: list[str] | None = None
    if args.id:
        meta, _ = read_spec(resolve(handoff_root(), args.id))
        paths = spec_lesson_files(meta)
        domains = parse_domains(meta.get("domains", ""))
    else:
        paths = lesson_files(skill) + lesson_files(project)
    for path in paths:
        tier, base = ("project", project) if path.is_relative_to(project) else ("skill", skill)
        here = (
            seen_counts(read_or_empty(project / path.relative_to(base))) if tier == "skill" else {}
        )
        for audience in LESSON_SECTIONS:
            lessons = [
                lesson
                for lesson in read_lessons(path, audience)
                if domains is None or lesson.applies_to(domains)
            ]
            if lessons:
                print(f"{tier} · {path.relative_to(base)} · {audience}")
                for lesson in lessons:
                    extra = f"  (seen here {here[lesson.id][0]}x)" if lesson.id in here else ""
                    print(f"  {lesson.id}  [{', '.join(lesson.domains)}]{extra}  {lesson.text}")
    return 0


def recurring_lessons() -> list[tuple[str, Lesson]]:
    """(file, lesson) for every lesson seen more than once, counting both tiers."""
    skill, project = lessons_dir(), project_lessons_dir()
    found = []
    for path in lesson_files(skill):
        here = seen_counts(read_or_empty(project / path.relative_to(skill)))
        for lesson in read_lessons(path):
            lesson = with_project_counts(lesson, here)
            if lesson.seen > 1:
                found.append((f"skill/{path.relative_to(skill)}", lesson))
    for path in lesson_files(project):
        found += [
            (f"project/{path.relative_to(project)}", lesson)
            for lesson in read_lessons(path)
            if lesson.seen > 1
        ]
    return found


FINDING_RE = re.compile(r"^#### R\d+-\d+ \[(\w+)\]", re.MULTILINE)
CATEGORY_RE = re.compile(r"^- \*\*Category:\*\*[ \t]*`?([a-z-]+)`?", re.MULTILINE)


def review_findings(folder: Path) -> list[tuple[str, str]]:
    """(severity, category) for every finding in review.md; category 'uncategorized' if absent."""
    path = folder / "review.md"
    if not path.is_file():
        return []
    text = strip_comments(path.read_text(encoding="utf-8"))
    starts = list(FINDING_RE.finditer(text))
    findings = []
    for index, match in enumerate(starts):
        end = starts[index + 1].start() if index + 1 < len(starts) else len(text)
        category = CATEGORY_RE.search(text, match.end(), end)
        findings.append((match.group(1), category.group(1) if category else "uncategorized"))
    return findings


def cmd_stats(_args: argparse.Namespace) -> int:
    """Review findings per implementer and category: the raw material for model profiles."""
    table: dict[str, dict[str, int]] = {}
    handoffs: dict[str, int] = {}
    rounds: dict[str, int] = {}
    for folder in all_handoffs(handoff_root()):
        try:
            meta, body = read_spec(folder)
        except HandoffError:
            continue
        who = meta.get("implementer") or "(unrecorded)"
        handoffs[who] = handoffs.get(who, 0) + 1
        rounds[who] = rounds.get(who, 0) + int(meta.get("round", "0") or 0)
        entries = [
            (f"{category} [{severity}]", category) for severity, category in review_findings(folder)
        ]
        # An amendment is the implementer correcting the spec: like a spec gap, it is charged
        # to the orchestrator, whether review then ratified it or not.
        entries += [(f"amendment: {row[1]}", "spec-gap") for row in amendments(body)]
        for key, category in entries:
            # A spec gap is the orchestrator's mistake, not the implementer's.
            owner = "(orchestrator)" if category == "spec-gap" else who
            table.setdefault(owner, {})[key] = table.setdefault(owner, {}).get(key, 0) + 1
    if not handoffs:
        print("No handoffs yet.")
        return 0
    for who in sorted(set(handoffs) | set(table)):
        findings = table.get(who, {})
        if who not in handoffs:
            print(f"{who}: {sum(findings.values())} finding(s)")
            for key, count in sorted(findings.items(), key=lambda item: (-item[1], item[0])):
                print(f"  {count:>3}  {key}")
            continue
        print(
            f"{who}: {handoffs[who]} handoff(s), {rounds[who]} round(s), "
            f"{sum(findings.values())} finding(s)"
        )
        for key, count in sorted(findings.items(), key=lambda item: (-item[1], item[0])):
            print(f"  {count:>3}  {key}")
    recurring = recurring_lessons()
    limits = [item for item in recurring if item[1].briefed >= LIMIT_AFTER_BRIEFED]
    if limits:
        print(
            f"\nLimits: recurred {LIMIT_AFTER_BRIEFED}+ times while in the brief. The lesson "
            "stopped helping; record it in the model's Profile and compensate in spec and review:"
        )
        for file, lesson in sorted(limits, key=lambda item: -item[1].briefed):
            print(f"  {lesson.briefed}x briefed  {file} {lesson.id}  {lesson.text}")
    if recurring:
        print("\nRecurring lessons (seen, of which while briefed):")
        for file, lesson in sorted(recurring, key=lambda item: (-item[1].seen, item[1].id)):
            print(f"  {lesson.seen}x ({lesson.briefed})  {file} {lesson.id}  {lesson.text}")
    return 0


# ── Setup ────────────────────────────────────────────────────────────────────
#
# What differs between machines and people (which model orchestrates, which implements, how a
# brief reaches it, the owner's preferences) lives in one file outside the skill and outside
# every project, so that the skill itself stays model- and platform-agnostic.


def setup_file() -> Path:
    """`HANDOFF_SETUP`, else `$XDG_CONFIG_HOME/specbaton/setup.md` (default `~/.config`)."""
    override = os.environ.get("HANDOFF_SETUP")
    if override:
        return Path(override).expanduser()
    config = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(config) / "specbaton" / "setup.md"


def cmd_setup(args: argparse.Namespace) -> int:
    path = setup_file()
    if args.init:
        if path.exists():
            raise HandoffError(f"{path} already exists; edit it instead.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render("setup.md", {}), encoding="utf-8")
        print(f"{path} (from the template: fill it in with the owner before the first dispatch)")
        return 0
    if not path.is_file():
        print(
            f"No setup file at {path}. Create one with `setup --init` and fill it in with the "
            "owner: which model orchestrates, which implements, how briefs reach it, and their "
            "preferences."
        )
        return 1
    print(f"# Setup file: {path}\n")
    print(path.read_text(encoding="utf-8").rstrip("\n"))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="handoff",
        description="Manage spec handoffs between an orchestrating and an implementing agent.",
    )
    parser.add_argument("--version", action="version", version=f"handoff {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create a handoff from the spec template")
    new.add_argument("title")
    new.add_argument("--slug")
    new.add_argument("--base", help="base commit (default: current HEAD)")
    new.add_argument("--audit", action="store_true", help="use the security-audit template")
    new.set_defaults(func=cmd_new)

    sub.add_parser("list", help="list handoffs").set_defaults(func=cmd_list)

    status = sub.add_parser("status", help="change status (validated)")
    status.add_argument("id")
    status.add_argument("state", choices=STATES)
    status.add_argument("--force", action="store_true", help="skip transition and content checks")
    status.set_defaults(func=cmd_status)

    check = sub.add_parser("check", help="lint the spec and the latest report round")
    check.add_argument("id")
    check.set_defaults(func=cmd_check)

    rnd = sub.add_parser("round", help="append a round skeleton to report.md or review.md")
    rnd.add_argument("id")
    rnd.add_argument("kind", choices=("report", "review"))
    rnd.set_defaults(func=cmd_round)

    brief = sub.add_parser("brief", help="print the message to send to the other agent")
    brief.add_argument("id")
    brief.add_argument("--role", choices=("implementer", "reviewer"), default="implementer")
    brief.set_defaults(func=cmd_brief)

    stats = sub.add_parser("stats", help="review findings per implementer and category")
    stats.set_defaults(func=cmd_stats)

    setup = sub.add_parser(
        "setup", help="print this machine's setup: models, dispatch, the owner's preferences"
    )
    setup.add_argument("--init", action="store_true", help="create it from the template")
    setup.set_defaults(func=cmd_setup)

    lesson = sub.add_parser(
        "lesson", help="record model-behaviour lessons (global, per kind or model, by domain)"
    )
    lesson_sub = lesson.add_subparsers(dest="lesson_command", required=True)
    add = lesson_sub.add_parser("add", help="add a lesson learned from a handoff")
    add.add_argument("id", help="the handoff the lesson came from")
    add.add_argument("text")
    add.add_argument(
        "--finding", help="review finding ID, e.g. R1-2 (named in the hint for review.md)"
    )
    add.add_argument(
        "--model", action="store_true", help="file it under the implementing model, not the kind"
    )
    add.add_argument(
        "--for", dest="audience", choices=tuple(LESSON_SECTIONS), default="implementer"
    )
    add.add_argument(
        "--domains",
        required=True,
        help=f"comma-separated, from: {', '.join(DOMAINS)} (general goes to every handoff)",
    )
    add.set_defaults(func=cmd_lesson_add)
    seen = lesson_sub.add_parser("seen", help="count a lesson again instead of duplicating it")
    seen.add_argument("lesson", help="lesson ID, e.g. A1")
    seen.add_argument("id", help="the handoff where it recurred")
    seen.add_argument("--finding")
    seen.add_argument(
        "--briefed",
        action="store_true",
        help="the lesson was in this handoff's brief (detected automatically after `brief`)",
    )
    seen.set_defaults(func=cmd_lesson_seen)
    lst = lesson_sub.add_parser("list", help="lessons for one handoff, or all")
    lst.add_argument("id", nargs="?")
    lst.set_defaults(func=cmd_lesson_list)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except HandoffError as error:
        print(f"handoff: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
