# 056: Match show years however they are written

## Status

Completed

## Outcome

As the owner, I need a follow-up series kept apart from the original, such as
`Frasier` (1993, 11 seasons) and `Frasier (2023)`, whichever way a download
writes the year.

## Context

`Frasier (2023) - S02E05` was filed into `Frasier (2023)`, but
`Frasier.2023.S02E05` found no folder and could create `Frasier 2023` beside it.
Folders such as `Dark Matter 2024` and `Scrubs 2026` have the same unbracketed
form.

## Scope

- Find a show folder whether the year is bracketed in the name, the folder,
  both or neither.
- Bracket the year when a new show folder is created.

## Out of scope

- Renaming existing folders with an unbracketed year.
- Choosing a series when the name has no year. It goes to the folder without a
  year, and stays in staging if that episode is already there (REQ-054).

## Acceptance criteria

1. Given `Frasier` and `Frasier (2023)`, when `Frasier.2023.S02E05` is filed,
   then it goes into `Frasier (2023)` and no folder is created.
2. Given `Dark Matter 2024`, when `Dark Matter (2024) - S02E11` is filed, then
   it goes there and takes that folder's spelling.
3. Given folders in both forms, when a name matches one exactly, then that one
   is used.
4. Given no folder, when `Scrubs.2026.S01E01` is filed, then `Scrubs (2026)` is
   created.
5. Given a title that ends in a number, such as `Space 1999`, `Class of 2007` or
   `Cyberpunk 2077`, when filed, then no brackets are added. Only years from
   2000 to next year are treated as release years.

## Dependencies and decisions

- Extends the year rule of [REQ-054](054-unattendedAndTvFilingFixes.md).

## Verification

- `tests/test_showYearMatching.py`
- Four *Frasier* name styles were matched against the live library folders.

## Traceability

- Implementation: `organiseMyVideo/video.py`, `organiseMyVideo/videoMove.py`
- Tests: `tests/test_showYearMatching.py`
- Documentation: `documentation/commandLineInterface.md`
- Pull request: none; branch `bugfix/056-showYearMatching`
- Agent runs: None

## Change history

- 2026-12-15: created and completed.
