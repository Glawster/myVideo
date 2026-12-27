"""REQ-058: the application is myVideo, run as ``myvideo``."""

from pathlib import Path

import pytest

import myVideo.__main__ as applicationMain
from myVideo import VideoOrganizer
from myVideo.cameraFormat import _mountedCardFind
from myVideo.cameraImport import cameraCardIdResolve
from myVideo.cameraInventory import CameraInventory
from myVideo.filesystemOperations import FilesystemOperations


def testDistributionAndCommandNames():
    path = Path(__file__).parents[1] / "pyproject.toml"
    text = path.read_text(encoding="utf-8")
    assert '\nname = "myVideo"\n' in text
    assert '[project.scripts]\nmyvideo = "myVideo.cli:main"\n\n' in text


@pytest.mark.parametrize("arguments", [["--help"], ["camera", "--help"]])
def testHelpNamesTheCommand(arguments, capsys):
    with pytest.raises(SystemExit):
        applicationMain.main(arguments)
    output = capsys.readouterr().out
    assert output.startswith("usage: myvideo")
    assert "organiseMyVideo" not in output


@pytest.mark.parametrize("name", ["myVideo", "organiseMyVideo"])
def testCardLabelIsFoundUnderEitherName(tmp_path, name):
    card = tmp_path / "media" / "CARD"
    (card / "DCIM").mkdir(parents=True)
    (card / f"{name}.018").write_text('{"cardId": 18}', encoding="utf-8")
    assert cameraCardIdResolve(card / "DCIM") == 18
    assert _mountedCardFind(18, mountRoots=[card.parent]) == card.resolve()


def testConfirmedScanReplacesOldCardLabel(tmp_path):
    card = tmp_path / "CARD"
    (card / "DCIM").mkdir(parents=True)
    old = card / "organiseMyVideo.018"
    old.write_text('{"cardId": 18}', encoding="utf-8")
    database = tmp_path / "catalogue.sqlite"

    dry = CameraInventory(dryRun=True, databasePath=database)
    record = dry.inventoryPersist(dry.inventoryScan(card))
    assert record.cardId == 18
    assert record.files == ()
    assert old.exists()

    live = CameraInventory(dryRun=False, databasePath=database)
    live.inventoryPersist(live.inventoryScan(card))
    assert not old.exists()
    assert (card / "myVideo.018").is_file()


def testOldQuarantineIsStillExcludedFromCleaning(tmp_path):
    organizer = VideoOrganizer(str(tmp_path), dryRun=True)
    for name in (".myVideo-quarantine", ".organiseMyVideo-quarantine"):
        assert not organizer._cleanPathIsContained(tmp_path / name / "film.mkv")
    assert organizer._cleanPathIsContained(tmp_path / "film.mkv")


def testNewQuarantineUsesNewName(tmp_path):
    item = tmp_path / "old.torrent"
    item.write_text("x", encoding="utf-8")
    FilesystemOperations(dryRun=False).quarantine(item, sourceRoot=tmp_path)
    assert (tmp_path / ".myVideo-quarantine" / "old.torrent").is_file()
