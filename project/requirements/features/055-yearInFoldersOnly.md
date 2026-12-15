# 055: Year in folder names only

## Status

Withdrawn

## Outcome

As the owner, I wanted the release year in movie and TV show folder names but
not in file names, so that Plex would not display it.

## Why it was withdrawn

Plex shows the title of the film or episode it has matched, not the file name.
The owner's Plex library was checked on 2026-12-15:

- None of its 1,779 movie titles and 13,735 episode titles contains a bracketed
  year, although nearly all movie files do.
- 33 of 277 show titles do, such as `Castle (2009)`. That year is part of Plex's
  own title; the `Castle` folder has none.

Renaming about 3,200 videos would therefore have changed nothing on screen,
while the year in a movie file name helps Plex choose the right film.

The change was built and tested on `feature/055-yearInFoldersOnly`, commit
`ef4dcee`, but never merged. The branch was deleted, and no library file was
renamed by it.

## Decision

- Movie files stay `Title (Year)/Title (Year).mkv`.
- Episodes keep the names they have, with or without a year.
- The year in a show folder separates series with the same name and must stay,
  as in `Frasier` and `Frasier (2023)`. See
  [REQ-056](056-showYearMatching.md).

## Change history

- 2026-12-15: created at the owner's request, then withdrawn with their
  agreement once Plex had been checked.
