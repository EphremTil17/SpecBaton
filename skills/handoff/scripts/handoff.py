#!/usr/bin/env python3
"""Manage spec handoffs between an orchestrating agent and an implementing agent.

Standard library only, so it runs wherever the agent runs. See ../SKILL.md.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import subprocess
import sys
from pathlib import Path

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

# Lessons are global (they live with the skill, not the project) and come in two kinds of file:
# one per handoff kind (implement, audit) and one per implementing model. Each has a section per
# audience. A lesson seen again gets its count raised instead of a duplicate, so a recurring
# lesson in a model file is evidence of that model's limits.
LESSON_SECTIONS = {"implementer": "## For implementers", "orchestrator": "## For orchestrators"}
LESSON_PREFIX = {"implement": "I", "audit": "A", "model": "M"}
LESSON_RE = re.compile(r"^- \*\*([IAM]\d+)\*\* \[seen (\d+): ([^\]]*)\] (.+)$", re.MULTILINE)
LESSON_SOFT_LIMIT = 25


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


def check_spec(meta: dict[str, str], body: str) -> list[str]:
    errors = []
    if meta.get("status") not in STATES:
        allowed = ", ".join(STATES)
        errors.append(f"frontmatter status {meta.get('status')!r} is not one of {allowed}")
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
        if errors:
            raise HandoffError(f"Cannot move to {target}:\n  - " + "\n  - ".join(errors))
    if target == "implementing":
        meta["round"] = str(int(meta.get("round", "0") or 0) + 1)
    meta["status"] = target
    write_spec(folder, meta, body)
    print(f"{folder.name}: {current} → {target} (round {meta.get('round')})")
    if target in {"in-review", "accepted"} and (unproven := unproven_cases(folder)):
        print(f"note: not proven passing in the latest report: {', '.join(unproven)}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, body = read_spec(folder)
    errors = check_spec(meta, body) + check_report(folder, meta, body)
    if errors:
        print(f"{folder.name}: {len(errors)} problem(s)")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(
        f"{folder.name}: ok ({len(acceptance_cases(body))} acceptance cases, status "
        f"{meta.get('status')}, round {meta.get('round')})"
    )
    if unproven := unproven_cases(folder):
        print(f"note: not proven passing in the latest report: {', '.join(unproven)}")
    return 0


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
    if args.role == "reviewer":
        text = f"""\
You are reviewing handoff {number}: {title}.

Read {spec} for the intent (invariants, decisions, acceptance cases), then the diff:
  git diff {meta.get("base")}...{meta.get("branch")}
Follow {SKILL_DIR / "references" / "reviewing.md"}. The implementer's claims are in {report};
treat them as pointers, not evidence: re-run the verification and try to break the change
beyond the listed cases.

Write your findings as a new round in {review} (`{run} round {number} review` adds the
skeleton). Do not change the code, the branch, or the spec's status."""
    else:
        followup = ""
        if meta.get("status") == "changes-requested" and review.is_file():
            followup = (
                f"\nThis is a follow-up round. Address every finding in the latest round of "
                f"{review}; the spec may have new acceptance cases.\n"
            )
        audit = ""
        if meta.get("kind") == "audit":
            audit = (
                "This is an authorized, defensive security review of the owner's own system. "
                'Read the spec\'s\n"Authorization" and "Rules of engagement" sections '
                "first. Report findings; change no code.\n\n"
            )
        if meta.get("kind") == "audit":
            where = (
                "Work only where its Scope and Rules of engagement say, never in a deployed "
                "checkout."
            )
        else:
            where = (
                f"Work on branch {meta.get('branch')} in a separate worktree, never in a "
                "deployed checkout."
            )
        text = f"""\
You are implementing handoff {number}: {title}.

{audit}Read {spec} in full. It is the complete contract: follow its "Implementer contract" section
exactly. {where}
{followup}
Start:   {run} status {number} implementing
Report:  {run} round {number} report   (then fill in {report})
Finish:  {run} check {number}   must pass, then   {run} status {number} in-review

Guide: {SKILL_DIR / "references" / "implementing.md"}
Never deploy, restart services, push, or edit the spec beyond its status."""
        lessons = applicable_lessons(meta, "implementer")
        if lessons:
            text += (
                "\n\nLessons from earlier handoffs. Follow them; they come from review findings:\n"
                + "\n".join(f"- {text_}" for _, text_ in lessons)
            )
    print(text)
    return 0


# ── Lessons ──────────────────────────────────────────────────────────────────


def lessons_dir() -> Path:
    override = os.environ.get("HANDOFF_LESSONS_DIR")
    return Path(override) if override else SKILL_DIR / "lessons"


def spec_kind(meta: dict[str, str]) -> str:
    return "audit" if meta.get("kind") == "audit" else "implement"


def model_slug(meta: dict[str, str]) -> str | None:
    """`gemini-4-hydrogen-high / agy / auto mode` → `gemini-4-hydrogen-high`."""
    implementer = meta.get("implementer", "").split("/", 1)[0].strip()
    return slugify(implementer) if implementer else None


def lessons_file(scope: str, meta: dict[str, str]) -> Path:
    if scope == "model":
        slug = model_slug(meta)
        if not slug:
            raise HandoffError("the spec's implementer: field is empty; cannot pick a model file")
        return lessons_dir() / "models" / f"{slug}.md"
    return lessons_dir() / f"{scope}.md"


def new_lessons_text(scope: str, path: Path) -> str:
    profile = ""
    if scope == "model":
        profile = (
            "## Profile\n\nStrengths, weaknesses and setup notes, kept current by the "
            "orchestrator.\n\n"
        )
    return (
        f"# Lessons: {path.stem}\n\n"
        "Curated by the orchestrator from review findings. `brief` shows the implementer "
        "section to\nevery implementer it applies to. A lesson seen again gets its count raised, "
        "not a duplicate.\n\n"
        f"{profile}{LESSON_SECTIONS['implementer']}\n\n{LESSON_SECTIONS['orchestrator']}\n"
    )


def read_lessons(path: Path, audience: str | None = None) -> list[tuple[str, str]]:
    """(id, text) of the lessons in one file, optionally only one audience's section."""
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    if audience:
        heading = LESSON_SECTIONS[audience]
        start = text.find(heading)
        if start < 0:
            return []
        end = text.find("\n## ", start + len(heading))
        text = text[start : end if end >= 0 else len(text)]
    return [(match.group(1), match.group(4)) for match in LESSON_RE.finditer(text)]


def applicable_lessons(meta: dict[str, str], audience: str) -> list[tuple[str, str]]:
    paths = [lessons_file(spec_kind(meta), meta)]
    if model_slug(meta):
        paths.append(lessons_file("model", meta))
    return [lesson for path in paths for lesson in read_lessons(path, audience)]


def lesson_ref(folder: Path, finding: str | None) -> str:
    # The handoff folder names its project (<project>/.agents/handoffs/<id>); the current
    # directory does not, since a linked worktree's toplevel is the worktree's own folder.
    handoffs = folder.resolve().parent
    if handoffs.name == "handoffs" and handoffs.parent.name == ".agents":
        project = handoffs.parent.parent.name
    else:
        common = _git("rev-parse", "--path-format=absolute", "--git-common-dir")
        top = Path(common).parent if common and Path(common).name == ".git" else None
        project = (top or Path(_git("rev-parse", "--show-toplevel") or folder.parent)).name
    return f"{project}#{folder.name[:4]}" + (f"/{finding}" if finding else "")


def cmd_lesson_add(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, _ = read_spec(folder)
    scope = "model" if args.model else spec_kind(meta)
    path = lessons_file(scope, meta)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8") if path.is_file() else new_lessons_text(scope, path)
    heading = LESSON_SECTIONS[args.audience]
    if heading not in text:
        text = text.rstrip("\n") + f"\n\n{heading}\n"
    numbers = [int(match.group(1)[1:]) for match in LESSON_RE.finditer(text)]
    lesson_id = f"{LESSON_PREFIX[scope]}{max(numbers, default=0) + 1}"
    lesson_text = " ".join(args.text.split())
    line = f"- **{lesson_id}** [seen 1: {lesson_ref(folder, args.finding)}] {lesson_text}"
    start = text.index(heading) + len(heading)
    end = text.find("\n## ", start)
    end = len(text.rstrip("\n")) if end < 0 else end
    section = text[start:end].rstrip("\n")
    text = text[:start] + section + ("\n" if section else "\n\n") + line + "\n" + text[end:]
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
    print(f"{lesson_id} added to {path}")
    count = len(read_lessons(path, args.audience))
    if count > LESSON_SOFT_LIMIT:
        print(f"note: {count} lessons in that section; merge or retire some so briefs stay short")
    return 0


def cmd_lesson_seen(args: argparse.Namespace) -> int:
    folder = resolve(handoff_root(), args.id)
    meta, _ = read_spec(folder)
    prefix = args.lesson[:1].upper()
    scope = {value: key for key, value in LESSON_PREFIX.items()}.get(prefix)
    if scope is None:
        raise HandoffError(f"lesson IDs start with I, A or M, not {args.lesson!r}")
    path = lessons_file(scope, meta)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    for match in LESSON_RE.finditer(text):
        if match.group(1) == args.lesson.upper():
            refs = f"{match.group(3)}, {lesson_ref(folder, args.finding)}"
            seen = int(match.group(2)) + 1
            line = f"- **{match.group(1)}** [seen {seen}: {refs}] {match.group(4)}"
            path.write_text(text[: match.start()] + line + text[match.end() :], encoding="utf-8")
            print(f"{match.group(1)} seen {seen} times ({path})")
            return 0
    raise HandoffError(f"no lesson {args.lesson} in {path}")


def cmd_lesson_list(args: argparse.Namespace) -> int:
    if args.id:
        meta, _ = read_spec(resolve(handoff_root(), args.id))
        paths = [lessons_file(spec_kind(meta), meta)]
        if model_slug(meta):
            paths.append(lessons_file("model", meta))
    else:
        paths = sorted(lessons_dir().glob("*.md")) + sorted(lessons_dir().glob("models/*.md"))
    for path in paths:
        for audience in LESSON_SECTIONS:
            lessons = read_lessons(path, audience)
            if lessons:
                print(f"{path.relative_to(lessons_dir())} · {audience}")
                for lesson_id, text in lessons:
                    print(f"  {lesson_id}  {text}")
    return 0


def recurring_lessons() -> list[tuple[str, str, int, str]]:
    """(file, id, seen, text) for every lesson seen more than once."""
    found = []
    paths = sorted(lessons_dir().glob("*.md")) + sorted(lessons_dir().glob("models/*.md"))
    for path in paths:
        for match in LESSON_RE.finditer(path.read_text(encoding="utf-8")):
            if int(match.group(2)) > 1:
                found.append(
                    (
                        str(path.relative_to(lessons_dir())),
                        match.group(1),
                        int(match.group(2)),
                        match.group(4),
                    )
                )
    return found


FINDING_RE = re.compile(r"^#### R\d+-\d+ \[(\w+)\]", re.MULTILINE)
CATEGORY_RE = re.compile(r"^- \*\*Category:\*\*\s*`?([a-z-]+)`?", re.MULTILINE)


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
            meta, _ = read_spec(folder)
        except HandoffError:
            continue
        who = meta.get("implementer") or "(unrecorded)"
        handoffs[who] = handoffs.get(who, 0) + 1
        rounds[who] = rounds.get(who, 0) + int(meta.get("round", "0") or 0)
        for severity, category in review_findings(folder):
            key = f"{category} [{severity}]"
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
    if recurring:
        print("\nRecurring lessons (a briefed lesson that keeps recurring is a limit, not a slip):")
        for file, lesson_id, seen, text in sorted(recurring, key=lambda item: -item[2]):
            print(f"  {seen}x  {file} {lesson_id}  {text}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="handoff",
        description="Manage spec handoffs between an orchestrating and an implementing agent.",
    )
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

    lesson = sub.add_parser("lesson", help="record what review taught (global, per kind or model)")
    lesson_sub = lesson.add_subparsers(dest="lesson_command", required=True)
    add = lesson_sub.add_parser("add", help="add a lesson learned from a handoff")
    add.add_argument("id", help="the handoff the lesson came from")
    add.add_argument("text")
    add.add_argument("--finding", help="review finding ID, e.g. R1-2")
    add.add_argument(
        "--model", action="store_true", help="file it under the implementing model, not the kind"
    )
    add.add_argument(
        "--for", dest="audience", choices=tuple(LESSON_SECTIONS), default="implementer"
    )
    add.set_defaults(func=cmd_lesson_add)
    seen = lesson_sub.add_parser("seen", help="count a lesson again instead of duplicating it")
    seen.add_argument("lesson", help="lesson ID, e.g. A1")
    seen.add_argument("id", help="the handoff where it recurred")
    seen.add_argument("--finding")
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
