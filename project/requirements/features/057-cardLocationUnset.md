# 057: Unset a card location

## Status

Completed

## Outcome

As the owner, I need to remove a numbered card's recorded location, so that a
card that is no longer in use stops showing as `in use` or `missing`.

## Context

`camera location --card N --set LOCATION` could set or overwrite a location,
but nothing could remove one: `--set ""` is rejected. The only way out was to
delete the row from the catalogue by hand.

## Scope

- `camera location --card N --unset` removes the card's location.
- The change is saved at once, the same as `--set`.
- `--set` and `--unset` cannot be given together.

## Out of scope

- The older `camera inventory --set-location` form.
- Keeping a location history.

## Acceptance criteria

1. Given card 18 at `CarBMW`, when `camera location --card 18 --unset` runs,
   then the location shows `unknown` and the output says it was removed.
2. Given a card with no location, when `--unset` runs, then nothing changes,
   no catalogue is created, and the output says no location was set.
3. Given two cards with locations, when one is unset, then the other keeps its
   location.
4. Given `--set` and `--unset` together, then the command stops with a usage
   error and changes nothing.

## Dependencies and decisions

- The `cardLocation` row is deleted, because the schema has no empty location.
  A card known only by its location therefore frees its number for reuse.

## Verification

- `tests/test_cardLocation.py`

## Traceability

- Implementation: `organiseMyVideo/cardLocation.py`, `organiseMyVideo/cameraCli.py`
- Tests: `tests/test_cardLocation.py`
- Documentation: `README.md`, `documentation/removableMediaUserGuide.md`
- Pull request: none; branch `feature/057-cardLocationUnset`
- Agent runs: None

## Change history

- 2026-12-19: created and completed.
