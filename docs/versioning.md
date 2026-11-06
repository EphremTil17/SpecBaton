# Versioning

SpecBaton follows [Semantic Versioning](https://semver.org). Every release is an annotated git
tag `v<major>.<minor>.<patch>` on the commit that ships it, with a matching file in
`changelog/`.

The skill is live: `~/.agents/skills/handoff` links to this repository's working tree, so every
agent runs whatever is checked out. A tag marks a state known to work, and `git checkout v0.3.0`
is the way back to one.

## What changes which number

While the major version is 0, the minor number takes the role of the major one.

| Change | Before 1.0 | From 1.0 |
| :-- | :-- | :-- |
| Something that worked stops working: a spec, report, lesson file or command written for the old version fails or changes meaning | minor | major |
| A new command, option, template field or guide section, with old files still valid | minor | minor |
| A fix, or a documentation change, with no new behaviour | patch | patch |
| Lessons or model profiles only (accumulated data) | patch | patch |

Examples from the history: `v0.3.0` made `domains:` required in specs, so a spec written for
`v0.2.3` fails `check`, which made it a minor release before 1.0. `v0.2.2` only fixed how specs
are parsed: a patch.

## Where the version lives

The same number is written in three places, which must always agree:

- `version` in `pyproject.toml`;
- `__version__` in `skills/handoff/scripts/handoff.py` (`handoff.py --version` prints it);
- the tag `v<version>`.

## Cutting a release

1. Decide the number with the table above.
2. Write `docs/changelog/v<version>.md` from the template below, and add it at the top of the
   table in `docs/changelog/README.md`.
3. Set the number in `pyproject.toml` and in `handoff.py`.
4. Lint (`ruff format --check`, `ruff check`, `pyright`) and run `handoff.py --version`.
5. Commit the release, with its changes, in one commit.
6. Tag it: `git tag -a v<version> -m "SpecBaton v<version>: <one-line summary>"`.

Changelog file template:

```markdown
# v<version> (<YYYY-MM-DD>)

<One sentence: what this release is about.>

## Added
## Changed
## Fixed
## Removed
```

Keep only the sections the release needs. Write for someone deciding whether to update: what
they can now do, what behaves differently, and what they must change in their own files.

## Releases before v0.4.0

Tags `v0.1.0` to `v0.3.0` were added afterwards, one per commit, dated like the commits they
mark. `pyproject.toml` said `0.1.0` in all of those commits; `v0.4.0` is the first release whose
files carry their own number.
