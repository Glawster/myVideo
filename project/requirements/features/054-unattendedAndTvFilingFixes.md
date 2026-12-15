# 054: Unattended runs and TV filing fixes

## Status

Completed

## Outcome

As the owner, I need `--auto` runs to finish without me, and TV episodes to be
filed under the right show and season without duplicating what I have, so that
an overnight run is safe.

## Context

The confirmed runs of 2026-12-14 and 2026-12-15 showed five defects:

- `--auto` still asked whether to merge two TV show folders, and waited over
  five hours overnight for an answer.
- Episodes were filed into `Season 01` beside an existing `Season 1`, so ten
  *Stick* episodes already in the library were filed again.
- `Constellation (2024) - S01E01 - …` was read as the show
  `Constellation (2024) -`.
- The folder `NCIS` was renamed `Ncis`, following lowercase release names.
- Quitting at a question ended only that step of a complete run, which went on
  and counted the step as `ok`.

The owner confirmed that season folders have no leading zero, as MCM writes
them, and asked that an unattended run skip any question it cannot resolve and
note it in the summary text.

## Scope

- Under `--auto`, no step asks a question. An unresolved one is skipped, changes
  nothing and is listed at the top of the dated summary file.
- File TV episodes into `Season N`, as REQ-017 and REQ-029 already require.
- Leave an episode in staging, with a warning, when the library already has that
  season and episode of the show.
- Drop separating dashes from parsed show names and episode titles.
- File `Show (YYYY)` into an existing `Show` folder when `series.xml` confirms
  the year.
- Keep a folder name that matches its `series.xml`, and give lowercase release
  names the existing folder's spelling.
- Quitting at a question stops a complete run, as Ctrl+C does.

## Out of scope

- Choosing between two copies of an episode, or replacing one.
- Repairing folders and duplicates already created by these defects.

## Acceptance criteria

1. Given `--auto` and duplicate TV show folders, when the library is scanned,
   then no question is asked, neither folder changes and the summary file lists
   the skipped question.
2. Given `--auto` without `--replace`, when a movie file is already in the
   library, then it is left in place and the skipped question is listed.
3. Given an episode of season 1, when it is filed, then it goes into `Season 1`.
4. Given an episode the library holds under another title, extension or padded
   season folder, when it is processed, then it stays in staging and both paths
   are reported.
5. Given `Show (2024) - S01E06 - Title`, when it is parsed, then the show is
   `Show (2024)` and the title is `Title`.
6. Given a `Show` folder of another or unknown year, when `Show (2024)` is
   filed, then it gets its own folder.
7. Given a folder `NCIS` whose `series.xml` says `NCIS`, when episodes are named
   `Ncis`, then the folder is not renamed.
8. Given a complete run, when the user quits at a question, then no later step
   runs and the run exits with status 130.

## Dependencies and decisions

- Corrects [REQ-053](053-completeDailyRun.md) and the season rule of
  [REQ-029](029-nonDestructiveMediaScan.md).
- Quitting a single command still exits with status 0.

## Verification

- `tests/test_unattendedAndTvNaming.py`, `tests/test_completeRun.py`, and the
  filing tests in `tests/test_organiseMyVideo.py`, which now expect `Season N`.
- The names of all 14,728 library TV videos were parsed before and after. Only
  the 124 using ` - ` separators changed, and none became a rename candidate.
- A full unattended dry run on 2026-12-15 planned no renames. An earlier one had
  planned to drop the year from about 400 filed episodes, so library scans now
  keep it.

## Traceability

- Implementation: `organiseMyVideo/videoMove.py`, `organiseMyVideo/video.py`,
  `organiseMyVideo/videoRescan.py`, `organiseMyVideo/movieReplace.py`,
  `organiseMyVideo/mainLegacy.py`, `organiseMyVideo/userQuit.py`
- Tests: `tests/test_unattendedAndTvNaming.py`, `tests/test_completeRun.py`
- Documentation: `documentation/commandLineInterface.md`, `README.md`
- Pull request: none; branch `bugfix/054-unattendedAndTvNaming`
- Agent runs: None

## Change history

- 2026-12-15: created and completed from the log review of the overnight run.
