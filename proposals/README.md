# Proposals

The one way a change reaches the `handoff` and `conduct` skills from the projects that use them.
A proposal is one file in this folder, written from `TEMPLATE.md`. It arrives by pull request, or
directly on the maintainer's own machine; the maintainer decides each one, makes the change and
releases it. This folder is not part of either skill, so a file here changes what no agent runs.

## Writing a proposal

File one only after the skill's own steps: the friction recurred, you sorted it (a project's
quirk, a model's behaviour, a user preference and a one-off slip go elsewhere), and your user
agreed it should be sent.

1. **Look first.** Read the titles here and the open pull requests. If an open proposal covers
   the same pattern, do not write another: add a line under its "Seen again". If a declined one
   covers it, write a new one only when your instances answer the reason it was declined, and
   say so.
2. **Copy `TEMPLATE.md`** to `<date>-<skill>-<short-slug>.md`, for example
   `2026-12-11-conduct-reviewers-test-the-tests.md`. One proposal per change: three changes are
   three files, so each can be decided alone.
3. **Fill in every section.** The proposed wording is exact text, ready to paste, with the text
   it replaces. A proposal without wording is a complaint.
4. **Name no project.** The repository is public. No project names, components, file paths,
   hostnames, handoff numbers or people. Give the pattern for its whole kind of work, counts as
   evidence, and one example rewritten so it could be any project.
5. **Change nothing else.** A proposal never edits a skill, the version or the changelog. The
   maintainer does that when accepting it.

## Sending it

- **By pull request,** from anywhere: in a fresh clone or fork of
  <https://github.com/EphremTil17/SpecBaton>, on its own branch, add the one file to
  `proposals/` and open the pull request. Never work in an installed skill, or in a checkout
  that an install links to: a branch checked out there changes what every agent on that machine
  runs. A line for "Seen again" is a pull request that edits the existing file.
- **Directly,** only where the machine's setup file names a local `proposals/` folder (the
  maintainer's own machine): write the file there, and do not commit, branch or push.
- **Neither is possible:** save the file in your project's `.agents/proposals/` and tell your
  user.

Then tell your user the pull request's link or the file's name, in one line, and mark the entry
in your friction log `filed`.

## Deciding (the maintainer's session)

- Read the evidence against the skill as it is now: a default that already covers the friction
  and was not followed needs to be clearer or more prominent, not doubled.
- Check a proposal for project identifiers before it is committed or merged.
- Write the decision into the file's `## Decision` and set `status:`:
  - `accepted`: make the change yourself, in your own words where they are better, and name the
    release that carries it;
  - `declined`: say why, so that the next proposer with the same idea can answer it;
  - `deferred`: say what would decide it, usually an instance from a second project.
- A pull request is merged with its decision written in, whatever the decision, so that this
  folder holds every proposal. Merging one files it; only `accepted` changes a skill.
- Decided proposals stay here. They are the record of what was tried and refused.

## What a proposal can ask for

| `kind` | Asks for |
| :-- | :-- |
| `sharpen` | reword or move an existing default so it is followed |
| `add` | a new default, role, template field or command |
| `remove` | retire a line that stopped helping or misfires |
| `lesson` | promote a project lesson to `handoff`'s `lessons/`, or fold in recurrences of a skill lesson |
