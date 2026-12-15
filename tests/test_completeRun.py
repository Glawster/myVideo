"""REQ-053: a bare ``organiseMyVideo`` runs the complete daily workflow."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from organiseMyVideo import mainLegacy


@pytest.fixture
def folders(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    """Point every store the complete run checks at temporary folders."""
    paths = {
        name: tmp_path / name
        for name in ("source", "rugby", "adultSource", "adultDestination")
    }
    for path in paths.values():
        path.mkdir()
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "source": str(paths["source"]),
                "storage_locations": {
                    "rugbyStore": str(paths["rugby"]),
                    "adultSource": str(paths["adultSource"]),
                    "adultDestination": str(paths["adultDestination"]),
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(mainLegacy, "_getAppConfigPath", lambda: config)
    return paths


@pytest.fixture
def stepCalls(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    """Record each step's argv instead of running it."""
    calls: list[list[str]] = []
    realMain = mainLegacy.main

    def fakeMain(argv=None, **kwargs):
        if not argv or not {"media", "torrent"} & set(argv):
            return realMain(argv, **kwargs)
        calls.append(list(argv))
        return 0

    monkeypatch.setattr(mainLegacy, "main", fakeMain)
    return calls


def _labels(calls: list[list[str]]) -> list[str]:
    return [
        " ".join(
            word
            for word in call
            if word
            in {
                "media",
                "clean",
                "organise",
                "--rugby",
                "--adult",
                "torrent",
                "maintain",
            }
        )
        for call in calls
    ]


def testBareCommandRunsEveryStepAsDryRun(folders, stepCalls):
    status = mainLegacy.main([])

    assert status == 0
    assert _labels(stepCalls) == [
        "media clean",
        "media organise --rugby",
        "media organise",
        "media organise --adult",
        "torrent maintain",
    ]
    assert not any("--confirm" in call for call in stepCalls)


def testConfirmIsPassedToEveryStep(folders, stepCalls):
    status = mainLegacy.main(["--confirm"])

    assert status == 0
    assert len(stepCalls) == 5
    assert all("--confirm" in call for call in stepCalls)


def testAutoMakesEveryStepUnattended(folders, stepCalls):
    mainLegacy.main(["--auto"])

    assert len(stepCalls) == 5
    assert all("--auto" in call for call in stepCalls)


def testAutoIsAcceptedByEveryStep(folders, stepCalls):
    mainLegacy.main(["--auto"])

    parser = mainLegacy.buildParser()
    assert all(parser.parse_args(call).auto for call in stepCalls)


def testQuittingAtAQuestionStopsTheRun(folders, monkeypatch):
    from organiseMyVideo.userQuit import UserQuit

    calls: list[list[str]] = []
    realMain = mainLegacy.main

    def fakeMain(argv=None, **kwargs):
        calls.append(list(argv))
        if argv[:2] == ["media", "organise"] and "--rugby" not in argv:
            raise UserQuit()
        return 0

    monkeypatch.setattr(mainLegacy, "main", fakeMain)

    assert realMain([]) == 130
    assert len(calls) == 3


def testGivenSourceIsPassedToStagingSteps(folders, stepCalls, tmp_path):
    other = tmp_path / "other"
    other.mkdir()

    mainLegacy.main(["-s", str(other)])

    bySourceStep = {
        " ".join(call[:2]) + (" --adult" if "--adult" in call else ""): call
        for call in stepCalls
    }
    assert str(other) in bySourceStep["media clean"]
    assert str(other) in bySourceStep["torrent maintain"]
    assert str(other) not in bySourceStep["media organise --adult"]


def testUnmountedAdultDestinationIsSkipped(folders, stepCalls):
    folders["adultDestination"].rmdir()

    status = mainLegacy.main([])

    assert status == 0
    assert "media organise --adult" not in _labels(stepCalls)
    assert len(stepCalls) == 4


def testFailedStepIsReportedAndLaterStepsStillRun(
    folders, monkeypatch: pytest.MonkeyPatch
):
    calls: list[list[str]] = []
    realMain = mainLegacy.main

    def fakeMain(argv=None, **kwargs):
        if not argv:
            return realMain(argv, **kwargs)
        calls.append(list(argv))
        if argv[:2] == ["media", "clean"]:
            raise SystemExit(2)
        return 0

    monkeypatch.setattr(mainLegacy, "main", fakeMain)

    status = realMain([])

    assert status == 1
    assert len(calls) == 5


def testCancelStopsTheRun(folders, monkeypatch: pytest.MonkeyPatch):
    calls: list[list[str]] = []
    realMain = mainLegacy.main

    def fakeMain(argv=None, **kwargs):
        if not argv:
            return realMain(argv, **kwargs)
        calls.append(list(argv))
        return 130 if "--rugby" in argv else 0

    monkeypatch.setattr(mainLegacy, "main", fakeMain)

    assert realMain([]) == 130
    assert len(calls) == 2


def testNoTerminalWithoutAutoIsRefused(folders, stepCalls, monkeypatch):
    monkeypatch.setattr(mainLegacy, "_stdinIsTerminal", lambda: False)

    with pytest.raises(SystemExit) as exit:
        mainLegacy.main([])

    assert exit.value.code == 2
    assert stepCalls == []


def testLegacyModeFlagsAreNotACompleteRun(folders, stepCalls, monkeypatch):
    ran: list[str] = []
    monkeypatch.setattr(
        mainLegacy, "_runOrganizerWorkflow", lambda args, dryRun: ran.append("x") or 0
    )

    assert mainLegacy.main(["--clean"]) == 0
    assert ran == ["x"]
    assert stepCalls == []


def testSummaryIsOneShortLineForEachStep():
    summary = mainLegacy._completeRunSummary(
        [("Clean", "ok"), ("Adult", "skipped"), ("Torrent", "failed (1)")],
        dryRun=True,
        unmounted=[("rugby", Path("/mnt/raid/Rugby"), "not found")],
    )

    assert summary == (
        "COMPLETE RUN (DRY RUN)\n"
        "Clean:        ok\n"
        "Adult:        skipped\n"
        "Torrent:      failed (1)\n"
        "Not mounted:  1\n"
    )


def testStoreProblemSpotsMissingAndEmptyFolders(tmp_path: Path):
    from organiseMyVideo.libraryStores import storeProblem

    full = tmp_path / "full"
    full.mkdir()
    (full / "Film (2020)").mkdir()
    empty = tmp_path / "empty"
    empty.mkdir()

    assert storeProblem(full) is None
    assert storeProblem(empty) == "empty"
    assert storeProblem(tmp_path / "gone") == "not found"


def testUnmountedStoresAreWarnedAndSummarised(
    folders, stepCalls, tmp_path, monkeypatch, caplog
):
    movies = tmp_path / "Movies"
    movies.mkdir()
    (movies / "Film (2020)").mkdir()
    config = mainLegacy._getAppConfigPath()
    data = json.loads(config.read_text(encoding="utf-8"))
    data["storage_locations"]["movies"] = [str(movies), str(tmp_path / "gone")]
    data["storage_locations"]["tv"] = [str(tmp_path / "source")]
    config.write_text(json.dumps(data), encoding="utf-8")
    (folders["rugby"] / "Six Nations").mkdir()
    (folders["adultDestination"] / "Studio").mkdir()
    boxes: list[str] = []
    monkeypatch.setattr(mainLegacy, "drawBox", boxes.append)

    with caplog.at_level("WARNING"):
        assert mainLegacy.main([]) == 0

    assert (
        f"movie store not found, is its disk mounted? {tmp_path / 'gone'}"
        in caplog.text
    )
    assert f"TV store empty, is its disk mounted? {tmp_path / 'source'}" in caplog.text
    assert "rugby store" not in caplog.text
    summary = boxes[-1]
    assert "Not mounted:  2" in summary
    assert str(tmp_path) not in summary
    assert len(stepCalls) == 5


def testOrganiserWarnsAboutUnmountedConfiguredStores(tmp_path, monkeypatch, caplog):
    from organiseMyVideo import VideoOrganizer
    from organiseMyVideo import video as videoModule

    movies = tmp_path / "Movies"
    movies.mkdir()
    (movies / "Film (2020)").mkdir()
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "storage_locations": {
                    "movies": [str(movies)],
                    "tv": [str(tmp_path / "TV")],
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(videoModule, "APP_CONFIG_FILE", config)
    organizer = VideoOrganizer.__new__(VideoOrganizer)

    with caplog.at_level("WARNING"):
        organizer.scanStorageLocations()

    assert (
        f"library store not found, is its disk mounted? {tmp_path / 'TV'}"
        in caplog.text
    )
    assert str(movies) not in caplog.text.split("configured movie")[0]
