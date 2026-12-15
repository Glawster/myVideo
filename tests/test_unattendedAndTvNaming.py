"""REQ-054: unattended runs never ask, and TV episodes are filed correctly."""

from __future__ import annotations

from pathlib import Path

import pytest

from organiseMyVideo import VideoOrganizer


@pytest.fixture
def organizer(tmp_path: Path) -> VideoOrganizer:
    (tmp_path / "toFile").mkdir()
    (tmp_path / "TV").mkdir()
    built = VideoOrganizer(sourceDir=str(tmp_path / "toFile"), dryRun=False)
    built._enrichTvMetadata = lambda info, *args, **kwargs: info
    return built


def _show(tv: Path, name: str, seriesName: str = "", year: str = "") -> Path:
    folder = tv / name
    folder.mkdir(parents=True)
    if seriesName:
        (folder / "series.xml").write_text(
            f"<Series><LocalTitle>{seriesName}</LocalTitle>"
            f"<ProductionYear>{year}</ProductionYear></Series>",
            encoding="utf-8",
        )
    return folder


def _file(organizer: VideoOrganizer, tv: Path, name: str) -> bool:
    source = organizer.sourceDir / name
    source.write_bytes(b"new")
    info = organizer.parseTvFilename(name)
    return organizer.moveTvShow(source, info, [tv], interactive=False)


def _videos(folder: Path) -> list[str]:
    return sorted(
        str(path.relative_to(folder))
        for path in folder.rglob("*")
        if path.suffix in {".mkv", ".mp4"}
    )


def testSeasonFolderHasNoLeadingZero(organizer, tmp_path):
    tv = tmp_path / "TV"

    assert _file(organizer, tv, "Stick.S02E05.Go Time.mkv")

    assert (tv / "Stick" / "Season 2").is_dir()
    assert not (tv / "Stick" / "Season 02").exists()


@pytest.mark.parametrize(
    "existing",
    [
        "Season 1/Stick.S01E01.Pilot.mp4",
        "Season 01/Stick.S01E01.mkv",
        "Season 1/Stick.S01E01-E02.Pilot.mkv",
    ],
)
def testEpisodeAlreadyInLibraryIsLeftInStaging(organizer, tmp_path, existing):
    show = _show(tmp_path / "TV", "Stick")
    held = show / existing
    held.parent.mkdir()
    held.write_bytes(b"old")
    name = "stick.s01e01.1080p.web.h264.mkv"

    assert not _file(organizer, tmp_path / "TV", name)

    assert (organizer.sourceDir / name).exists()
    assert _videos(show) == [existing]
    assert held.read_bytes() == b"old"
    assert organizer._summaryInvestigations[0][0] == "TV episode already in library"


def testOtherEpisodesAreStillFiled(organizer, tmp_path):
    show = _show(tmp_path / "TV", "Stick")
    (show / "Season 1").mkdir()
    (show / "Season 1" / "Stick.S01E01.Pilot.mkv").write_bytes(b"old")

    assert _file(organizer, tmp_path / "TV", "Stick.S01E02.mkv")
    assert len(_videos(show)) == 2


def testDashSeparatorsAreNotPartOfTheNames(organizer):
    name = "Constellation (2024) - S01E06 - Paul Is Dead (1080p WEB-DL x265).mkv"

    info = organizer.parseTvFilename(name)

    assert info["showName"] == "Constellation (2024)"
    assert info["episodeTitle"] == "Paul Is Dead"


def testDashInsideAShowNameIsKept(organizer):
    info = organizer.parseTvFilename("Law & Order - SVU S03E02 Wrath.mkv")

    assert info["showName"] == "Law & Order - SVU"


def testDashLayoutInTheLibraryIsNotReportedAsNoise(organizer):
    assert not organizer._parsedTvEpisodeTitleNeedsCleanup(
        "Down Cemetery Road - S01E01 - Almost True.mkv"
    )


def testNameWithYearUsesTheFolderOfThatYear(organizer, tmp_path):
    show = _show(tmp_path / "TV", "Constellation", "Constellation", "2024")

    assert _file(
        organizer, tmp_path / "TV", "Constellation (2024) - S01E06 - Paul Is Dead.mkv"
    )

    assert len(_videos(show)) == 1
    assert Path(_videos(show)[0]).name.startswith("Constellation.S01E06")


@pytest.mark.parametrize("year", ["1978", ""])
def testNameWithYearIsNotFiledIntoAnotherShow(organizer, tmp_path, year):
    original = _show(tmp_path / "TV", "Battlestar Galactica", "x", year)

    assert _file(organizer, tmp_path / "TV", "Battlestar Galactica (2003) S01E01.mkv")

    assert _videos(original) == []
    assert (tmp_path / "TV" / "Battlestar Galactica (2003)" / "Season 1").is_dir()


def testLowercaseReleaseTakesTheFolderCase(organizer, tmp_path):
    show = _show(tmp_path / "TV", "NCIS", "NCIS", "2003")

    assert _file(organizer, tmp_path / "TV", "ncis.s24e06.1080p.web.h264.mkv")

    assert Path(_videos(show)[0]).name.startswith("NCIS.S24E06")


def testFileNamesCannotRenameAFolderThatMatchesItsMetadata(organizer, tmp_path):
    show = _show(tmp_path / "TV", "NCIS", "NCIS", "2003")

    name = organizer._resolveStoredTvShowFolderName(
        show, "NCIS", [show / "Season 24" / "Ncis.S24E06.Ride or Die.mkv"]
    )

    assert name == "NCIS"


def testUnattendedRunNeverPrompts(organizer, monkeypatch):
    monkeypatch.setattr("sys.stdin.isatty", lambda: True, raising=False)
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    assert organizer._shouldPromptInteractively()

    organizer.unattended = True

    assert not organizer._shouldPromptInteractively()


def testSkippedMergeQuestionIsNotedInTheSummary(organizer, tmp_path, monkeypatch):
    tv = tmp_path / "TV"
    for name in ("Constellation", "Constellation (2024)"):
        season = _show(tv, name) / "Season 1"
        season.mkdir()
        (season / "Constellation.S01E01.Pilot.mkv").write_bytes(b"x")
    organizer.unattended = True
    organizer.summaryReportPath = tmp_path / "summary.txt"
    monkeypatch.setattr(organizer, "scanStorageLocations", lambda: ([], [tv]))
    monkeypatch.setattr("sys.stdin.isatty", lambda: True, raising=False)
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)

    organizer.resetLibraryMetadata(target="tv")

    report = (tmp_path / "summary.txt").read_text(encoding="utf-8")
    assert "Questions skipped, nothing was changed for these:" in report
    assert "- Merge these TV show folders?" in report
    assert f"  {tv / 'Constellation (2024)'}" in report
    assert (tv / "Constellation").is_dir()
    assert (tv / "Constellation (2024)").is_dir()


def testSkippedReplacementIsNoted(organizer, tmp_path):
    organizer.unattended = True
    new, old = tmp_path / "new.mkv", tmp_path / "old.mkv"

    assert not organizer._offerMovieReplacement(new, old, old, {}, interactive=False)

    question, details = organizer._summarySkippedQuestions[0]
    assert question.startswith("Replace existing movie file?")
    assert str(new) in details[0]


def testNothingIsNotedWhenSomeoneCanAnswer(organizer):
    organizer._skipQuestion("Movie or TV show?", "file: x")

    assert organizer._summarySkippedQuestions == []


def testLibraryScanKeepsTheYearInFileNames(organizer, tmp_path):
    show = _show(tmp_path / "TV", "Castle", "Castle", "2009")
    season = show / "Season 1"
    season.mkdir()
    name = "Castle.2009.S01E01.Flowers.for.Your.Grave.mp4"
    (season / name).write_bytes(b"x")

    organizer._resetTvEpisodeTitleForFile(season / name)

    assert _videos(show) == [f"Season 1/{name}"]
