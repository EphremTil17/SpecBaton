# SpecBaton setup for this machine

What differs between machines and people: which model plays each role, how a brief reaches the
implementer, and the owner's standing preferences. The orchestrator reads it before its first
handoff in a session (`handoff.py setup` prints it), and it wins over the defaults in the skill's
guides where they differ.

It lives outside the skill and outside every project. Keep it current: when the owner states a
lasting preference about delegation, record it here. Never put secrets in it.

## Orchestrator

<!-- The model that writes specs, reviews and lands changes. The role needs strong judgment:
name the model the owner trusts with it, and say whether any other may orchestrate, including
the subagents of a parallel wave. -->

## Implementer

<!-- The default implementer as specs record it in `implementer:` (`model / tool / effort`), and
any alternatives with when to use them. -->

## Dispatch

<!-- How a brief reaches the implementer: pasted by hand, or a dispatcher from
references/dispatch.md (such as agy in tmux), with what this machine needs for it: trusted
folders, permission settings, the folder to launch from. -->

## Preferences

<!-- The owner's standing preferences: whether they watch the work and how, the permission
policy for the implementer, how to report cost, anything the orchestrator must always or never
do. -->

## Quota

<!-- How to check the implementer's remaining quota before each dispatch, and how much must
remain to start a round. Leave empty if quota is not a concern. -->

## Conduct

<!-- For the `conduct` skill: which model fills each tier (fast, mid, strong, strongest) and at
what effort, which model reviews, and whether panels may include other vendors' models through
`handoff`. -->

## Proposals

<!-- Optional, and only on the machine of someone who maintains the skills: the `proposals/`
folder of their SpecBaton checkout, so that proposals are written there directly. Leave it empty
everywhere else: orchestrators then send proposals as pull requests to the skills' repository. -->
