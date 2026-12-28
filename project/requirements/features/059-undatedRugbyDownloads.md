# 059: Undated rugby downloads

## Status

InProgress

## Outcome

As the owner, I need rugby matches saved from live streams to be filed without
typing their dates, because their names no longer include one.

## Context

Saved women's matches used to be named like
`14 FULL MATCH Exeter Chiefs v Gloucester Hartpury 01 11 25 - You.mp4`. They now
arrive as `LIVE JAECOO PWR Saracens vs Gloucester Hartpury.mkv`. `LIVE` was read
as part of the home team, and without a date the name fits every meeting of the
two teams, so [REQ-041](041-rugbyVideoFiling.md) held them all for review.

## Scope

- Ignore `LIVE` at the start of a name.
- When a name has no date or year and fits several fixtures, choose the one
  played in the seven days up to the file's modified time, which is when it was
  downloaded. Home and away must be as named.
- Show in the plan that the download date chose the fixture.

## Out of scope

- Setting the played date from the file. The date still comes from the fixture.
- Names that include a date or year, which must still agree with the fixture.

## Acceptance criteria

1. Given `LIVE JAECOO PWR Saracens vs Gloucester Hartpury.mkv` downloaded on the
   day of the 20 December 2026 match or up to seven days later, when it is
   planned, then it is filed as
   `Gloucester Hartpury/2026/261220 Saracens v Gloucester-Hartpury-PWR R5.mkv`.
2. Given a download made before the match, or more than seven days after it,
   when it is planned, then it is held with its candidates listed.
3. Given home and away the other way round from the recent match, or two recent
   matches, when it is planned, then it is held.
4. Given a date in the name, when it is planned, then the download date is not
   used.

## Dependencies and decisions

- Refines REQ-041, where the modified time could narrow candidates but was not
  used. The owner approved using it this way on 2026-12-28.
- A file copied without keeping its modified time looks newly downloaded, so it
  is held unless the teams met in the past week.

## Verification

- Unit tests with fixed file times, and a dry run on the two real downloads.

## Traceability

- Implementation: `myVideo/rugbyNames.py`, `myVideo/rugbyFiling.py`
- Tests: `tests/test_rugbyFiling.py`
- Documentation: `documentation/commandLineInterface.md`

## Change history

- 2026-12-28: created and implemented.
