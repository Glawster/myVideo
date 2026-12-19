"""Tests for persistent current-location metadata on numbered cards."""

from pathlib import Path

import pytest

import organiseMyVideo.__main__ as applicationMain
from organiseMyVideo import cardLocation as cardLocationModule
from organiseMyVideo import constants
from organiseMyVideo.__main__ import _cameraInventoryLocationRun
from organiseMyVideo.cameraInventory import CameraInventory
from organiseMyVideo.cardLocation import (
    cardLocationGet,
    cardLocationSet,
    cardLocationUnset,
)


def testCardLocationSetAndGet(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"

    cardLocationSet(
        17,
        "Car JSZ5017",
        databasePath=databasePath,
        dryRun=False,
    )

    assert cardLocationGet(17, databasePath=databasePath) == "Car JSZ5017"


def testDryRunLocationDoesNotReserveCard(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"

    result = cardLocationSet(
        7,
        "missing",
        databasePath=databasePath,
        dryRun=True,
    )

    assert result == "missing"
    assert not databasePath.exists()


def testRegisteredLocationReservesCardIdForSuggestions(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    service = CameraInventory(dryRun=True, databasePath=databasePath)

    cardLocationSet(1, "drawer", databasePath=databasePath, dryRun=False)
    cardLocationSet(2, "camera bag", databasePath=databasePath, dryRun=False)
    cardLocationSet(3, "missing", databasePath=databasePath, dryRun=False)

    assert service._cardIdsStored() == {1, 2, 3}
    assert service._cardIdNextAvailable() == 4


def testLocationCliCanRegisterMissingCard(
    tmp_path: Path,
    monkeypatch,
    capsys,
):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(cardLocationModule, "CAMERA_INVENTORY_DATABASE", databasePath)

    status = _cameraInventoryLocationRun(["--card", "7", "--set", "missing"])

    output = capsys.readouterr().out
    assert status == 0
    assert "CARD 7 LOCATION" in output
    assert "missing" in output
    assert "Persisted:        yes" in output
    assert cardLocationGet(7, databasePath=databasePath) == "missing"


def testLocationCliShowsKnownLocation(
    tmp_path: Path,
    monkeypatch,
    capsys,
):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(cardLocationModule, "CAMERA_INVENTORY_DATABASE", databasePath)
    cardLocationSet(
        17,
        "Car JSZ5017",
        databasePath=databasePath,
        dryRun=False,
    )

    status = _cameraInventoryLocationRun(["--card", "17"])

    output = capsys.readouterr().out
    assert status == 0
    assert "Car JSZ5017" in output


def testCameraLocationDirectCommand(
    tmp_path: Path,
    monkeypatch,
    capsys,
):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(constants, "CAMERA_INVENTORY_DATABASE", databasePath)

    assert (
        applicationMain.main(["camera", "location", "--card", "18", "--set", "CarBMW"])
        == 0
    )
    assert cardLocationGet(18, databasePath=databasePath) == "CarBMW"
    output = capsys.readouterr().out
    assert "CarBMW" in output
    assert "Persisted:        yes" in output

    assert applicationMain.main(["camera", "location", "--card", "18"]) == 0
    output = capsys.readouterr().out
    assert "CarBMW" in output


def testCardLocationUnsetRemovesLocation(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    cardLocationSet(5, "drawer", databasePath=databasePath, dryRun=False)

    removed = cardLocationUnset(5, databasePath=databasePath, dryRun=False)

    assert removed is True
    assert cardLocationGet(5, databasePath=databasePath) is None


def testCardLocationUnsetDryRunKeepsLocation(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    cardLocationSet(5, "drawer", databasePath=databasePath, dryRun=False)

    removed = cardLocationUnset(5, databasePath=databasePath, dryRun=True)

    assert removed is True
    assert cardLocationGet(5, databasePath=databasePath) == "drawer"


def testCardLocationUnsetWithoutLocationChangesNothing(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"

    removed = cardLocationUnset(9, databasePath=databasePath, dryRun=False)

    assert removed is False
    assert not databasePath.exists()


def testCardLocationUnsetLeavesOtherCards(tmp_path: Path):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    cardLocationSet(1, "drawer", databasePath=databasePath, dryRun=False)
    cardLocationSet(2, "camera bag", databasePath=databasePath, dryRun=False)

    cardLocationUnset(1, databasePath=databasePath, dryRun=False)

    assert cardLocationGet(1, databasePath=databasePath) is None
    assert cardLocationGet(2, databasePath=databasePath) == "camera bag"


def testCameraLocationUnsetCommand(
    tmp_path: Path,
    monkeypatch,
    capsys,
):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(constants, "CAMERA_INVENTORY_DATABASE", databasePath)
    cardLocationSet(18, "CarBMW", databasePath=databasePath, dryRun=False)

    status = applicationMain.main(["camera", "location", "--card", "18", "--unset"])

    output = capsys.readouterr().out
    assert status == 0
    assert "Location:         unknown" in output
    assert "Removed:          yes" in output
    assert cardLocationGet(18, databasePath=databasePath) is None


def testCameraLocationUnsetCommandWithoutLocation(
    tmp_path: Path,
    monkeypatch,
    capsys,
):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(constants, "CAMERA_INVENTORY_DATABASE", databasePath)

    status = applicationMain.main(["camera", "location", "--card", "18", "--unset"])

    output = capsys.readouterr().out
    assert status == 0
    assert "Removed:          no location was set" in output


def testCameraLocationRejectsSetWithUnset(tmp_path: Path, monkeypatch):
    databasePath = tmp_path / "mediaCatalogue.sqlite"
    monkeypatch.setattr(constants, "CAMERA_INVENTORY_DATABASE", databasePath)

    with pytest.raises(SystemExit) as error:
        applicationMain.main(
            ["camera", "location", "--card", "18", "--set", "CarBMW", "--unset"]
        )

    assert error.value.code == 2
    assert cardLocationGet(18, databasePath=databasePath) is None
