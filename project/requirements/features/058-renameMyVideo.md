# 058: Rename the application to myVideo

## Status

Completed

## Outcome

As the owner, I need the application to be called myVideo and run as `myvideo`,
so that its name matches the repository.

## Context

The repository was already `myVideo`; the application was `organiseMyVideo`.

## Scope

- The application, distribution, package and `python -m` name become `myVideo`.
- The command becomes `myvideo`; the `organiseMyVideo` command is removed.
- Configuration, state, `MYVIDEO_*` variables, card labels and quarantine
  folders use the new name.
- Card labels and quarantine folders with the old name are still recognised.

## Out of scope

- Rewriting earlier requirements, decisions, reviews, logs or manifests.
- Other repositories that mention `organiseMyVideo`.

## Acceptance criteria

1. Given an installation, when `myvideo --help` runs, then the usage line names
   `myvideo`.
2. Given a card labelled `organiseMyVideo.018`, when it is scanned, imported or
   formatted, then it is recognised as card 18.
3. Given that card, when a confirmed scan runs, then its label becomes
   `myVideo.018`.
4. Given an existing `.organiseMyVideo-quarantine` folder, when cleaning runs,
   then its contents are left alone.

## Dependencies and decisions

- [ADR-013](../../adr/013-applicationNameMyVideo.md)

## Verification

- `tests/test_applicationRename.py` and the full test suite.

## Change history

- 2026-12-27: created and completed at the owner's request.
