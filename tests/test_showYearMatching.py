"""REQ-056: the same show is found however its year is written."""

from __future__ import annotations

from pathlib import Path

import pytest

from organiseMyVideo import VideoOrganizer


@pytest.fixture
def organizer(tmp_path: Path) -> VideoOrganizer:
    (tmp_path / "toFile").mkdir()
    (tmp_path / "TV").mkdir()
    (tmp_path / "TV2").mkdir()
    built = VideoOrganizer(sourceDir=str(tmp_path / "toFile"), dryRun=False)
    built._enrichTvMetadata = lambda info, *args, **kwargs: info
    return built


def _file(organizer: VideoOrganizer, tv: Path, name: str) -> list[str]:
    source = organizer.sourceDir / name
    source.write_bytes(b"new")
    assert organizer.moveTvShow(
        source, organizer.parseTvFilename(name), [tv], interactive=False
    )
    return [str(path.relative_to(tv)) for path in tv.rglob("*.mkv")]


@pytest.mark.parametrize(
    "name",
    [
        "Frasier.2023.S02E05.Title.mkv",
        "Frasier 2023 S02E05 Title.mkv",
        "Frasier (2023) - S02E05 - Title.mkv",
        "frasier.2023.s02e05.title.mkv",
    ],
)
def testFollowUpSeriesIsKeptApartFromTheOriginal(organizer, tmp_path, name):
    tv = tmp_path / "TV"
    (tv / "Frasier").mkdir()
    (tv / "Frasier (2023)").mkdir()

    (filed,) = _file(organizer, tv, name)

    assert filed.startswith("Frasier (2023)/Season 2/")
    assert sorted(p.name for p in tv.iterdir()) == ["Frasier", "Frasier (2023)"]


def testNameWithoutAYearGoesToTheOriginal(organizer, tmp_path):
    tv = tmp_path / "TV"
    (tv / "Frasier").mkdir()
    (tv / "Frasier (2023)").mkdir()

    (filed,) = _file(organizer, tv, "Frasier.S02E05.Title.mkv")

    assert filed.startswith("Frasier/Season 2/")


def testFolderWithAnUnbracketedYearIsStillFound(organizer, tmp_path):
    tv = tmp_path / "TV"
    (tv / "Dark Matter").mkdir()
    (tv / "Dark Matter 2024").mkdir()

    (filed,) = _file(organizer, tv, "Dark Matter (2024) - S02E11 - Title.mkv")

    assert filed.startswith("Dark Matter 2024/Season 2/Dark.Matter.2024.S02E11")


def testNameAsGivenWinsInAnyStore(organizer, tmp_path):
    other = tmp_path / "TV" / "Frasier (2023)"
    given = tmp_path / "TV2" / "Frasier 2023"
    other.mkdir()
    given.mkdir()

    found = organizer.findExistingTvShowDir(
        "Frasier 2023", [tmp_path / "TV", tmp_path / "TV2"]
    )

    assert found == given


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Scrubs 2026", "Scrubs (2026)"),
        ("The Stand 2020", "The Stand (2020)"),
        ("Scrubs (2026)", "Scrubs (2026)"),
        ("Space 1999", "Space 1999"),
        ("Class of 2007", "Class of 2007"),
        ("Cyberpunk 2077", "Cyberpunk 2077"),
        ("1923", "1923"),
        ("Scrubs", "Scrubs"),
    ],
)
def testNewFoldersBracketOnlyAReleaseYear(organizer, name, expected):
    assert organizer._showNameWithBracketedYear(name) == expected
