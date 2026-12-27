# ADR-013: Name the application myVideo

## Status

Accepted — 2026-12-27. Supersedes the package-name decision in
[ADR-001](001-packagedCliLayout.md).

## Context

The repository is called `myVideo`, but the application, package and command
were still called `organiseMyVideo`.

## Options considered

1. Change only the displayed name and the command.
2. Rename everything and keep the old command as an alias.
3. Rename everything without an alias, still reading old names on stored media.

## Decision

Option 3. The application, distribution and package are `myVideo`; the command
is `myvideo`. Configuration, state, environment variables, card labels and
quarantine folders use the new name. Card labels and quarantine folders with
the old name are still recognised.

## Rationale

The owner asked for as complete a rename as possible and does not need the
`omv` helper kept working. Cards are offline media that cannot all be
relabelled at once, and an unrecognised label would lose the card's identity.

## Consequences

- The root-level package layout and lack of a root `main.py` from ADR-001 stand.
- This is an exception to the alias policy in
  [ADR-002](002-cliCompatibility.md) for the command name only; its mode-flag
  aliases are unchanged.
- Configuration and state folders are moved once by hand, as the README says.
- Earlier records under `project/` keep the old name and paths as history.

## Related requirements

- [REQ-058: Rename the application to myVideo](../requirements/features/058-renameMyVideo.md)
