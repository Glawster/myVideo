# 053: Complete daily run

## Status

Completed

## Outcome

As the owner, I need one command that runs the whole daily workflow as a dry
run, and the same command with `--confirm` that runs it for real, so that I do
not have to run and check each step separately every day.

## Context

On 2026-12-07 the owner asked for "a complete workflow for dry run and then for
confirm instead of separate runs", while keeping the separate commands, and
suggested `organiseMyVideo` and `organiseMyVideo --confirm` as the two forms.
Until then the daily routine was `media clean`, `media organise --rugby`,
`media organise`, `media organise --adult` and `torrent maintain`, each run
twice. The bare `organiseMyVideo` form ran only the movie and TV organiser.

## Scope

- With no command and no legacy mode flag, `organiseMyVideo` runs, in order:
  `media clean`, `media organise --rugby`, `media organise`,
  `media organise --adult` and `torrent maintain`.
- Dry run by default; `--confirm` is passed to every step.
- `--auto`, `--refresh` and `--key` apply to `media organise`; `-s PATH` to the
  clean, rugby, organise and torrent steps; `--debug` and `--quiet` to every
  step.
- Without `--auto`, the run needs a terminal, because `media organise` asks
  questions, such as before replacing a movie file.
- The rugby step is skipped when the rugby store is missing, and the adult step
  when its source or destination is missing.
- A closing summary box lists every step as `ok`, `skipped`, `failed (N)` or
  `cancelled`, one short line each, and the number of stores not mounted. The
  reasons and paths follow the box as warnings.
- Warn when an expected library store is not mounted: each configured movie
  and TV store, the rugby store and the adult destination. A store is taken as
  not mounted when its folder is missing or empty. Commands that load the movie
  and TV stores warn too, once for each store.

## Out of scope

- Changing any step's behaviour; each runs exactly as its own command.
- `media scan`, `--merge`, `--replace` and `--fixture`, which stay separate
  commands.
- Making a dry run of a later step see the changes an earlier step would make.

## Acceptance criteria

1. Given no command, when `organiseMyVideo` runs, then the five steps run in
   order as dry runs.
2. Given `--confirm`, when the run starts, then every step runs with
   `--confirm`.
3. Given a step that fails, when the run continues, then the later steps still
   run, the summary shows the failure and the run exits with status 1.
4. Given Ctrl+C during a step, when the step stops, then no later step runs and
   the run exits with status 130.
5. Given an unmounted adult destination, when the run reaches the adult step,
   then it is skipped with the reason and the run still succeeds.
6. Given no terminal and no `--auto`, when the run starts, then it is refused
   before any step runs.
7. Given a legacy mode flag such as `--clean`, `--rescan` or `--torrent`, when
   `organiseMyVideo` runs, then only that mode runs, as before.
8. Given any canonical command, when it runs, then it behaves as before.
9. Given a configured library store whose folder is missing or empty, when a
   complete run starts, then a warning names it, the summary counts it, and the
   steps still run.
10. Given a configured movie or TV store that is missing or empty, when any
    command loads the stores, then it warns once for that store.

## Dependencies and decisions

- Changes the no-command form listed in the compatibility interface: it now runs
  the complete daily run, which includes the former behaviour as its
  `media organise` step. `--source`, `--auto`, `--refresh` and `--key` still
  reach that step. Unlike the former form, a missing source is now refused.
- Each step is run through the same entry point as its own command, so its
  validation, logging and summary are unchanged.

## Verification

- `tests/test_completeRun.py`.
- The organiser startup tests in `tests/test_organiseMyVideo.py` now use
  `media organise`.

## Traceability

- Implementation: `organiseMyVideo/mainLegacy.py`,
  `organiseMyVideo/libraryStores.py`, `organiseMyVideo/video.py`
- Tests: `tests/test_completeRun.py`, `tests/test_organiseMyVideo.py`
- Documentation: `documentation/commandLineInterface.md`, `README.md`
- Pull request: none; merged locally from `feature/053-dailyWorkflow`
- Agent runs: None

## Change history

- 2026-12-07: created and completed at the owner's request; the owner then
  asked for a warning when a library disk is not mounted, and for a narrower
  summary box.
