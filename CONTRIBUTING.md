# Contributing to SpecBaton

The `handoff` and `conduct` skills improve from the friction of using them. A change reaches them
one way: as a **proposal**, one file in [`proposals/`](proposals/), written from
[`proposals/TEMPLATE.md`](proposals/TEMPLATE.md).

- **Anyone, on any machine,** sends a proposal as a pull request against
  <https://github.com/EphremTil17/SpecBaton> that adds that one file.
- **The maintainer,** on their own machine, can also have proposals written straight into their
  checkout's `proposals/` folder.

Either way it is the same file with the same requirements, and the maintainer decides it:
accepted and applied in a release, declined with the reason, or deferred. The decision is
written into the file, and decided proposals stay in the folder as the record.

[`proposals/README.md`](proposals/README.md) has the rules: what must be true before you write
one, how to check for an existing one, what each section needs, why it names no project, and how
to send it. Most proposals are written by an orchestrating agent after its user agreed; the
rules hold for people too.

A proposal never edits a skill. The maintainer makes accepted changes, runs the checks in the
README's "Development" section, and cuts the release.
