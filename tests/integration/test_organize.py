import sys
from threading import Event

import pytest

from raceframe import volume
from raceframe.core.culling.approval import approve, decide
from raceframe.core.culling.session import inventory
from raceframe.organization import latest, organize, undo
from tests.fixtures.culling import jpeg


@pytest.fixture(autouse=True)
def local_volume(tmp_path, monkeypatch):
    if sys.platform != "darwin":
        monkeypatch.setattr(volume, "internal_device", lambda: tmp_path.stat().st_dev)


def batch_for(root):
    b = inventory(root)
    for row in b.rows:
        if row.name.endswith("out.jpg"):
            decide(b, row, "apartar")
        elif row.name.endswith("wait.jpg"):
            decide(b, row, "revisar")
    approve(b)
    return b


def test_organize_two_folders_and_restore(tmp_path):
    root = tmp_path / "Fotos"
    before = {}
    for name in ["Uno", "Dos"]:
        d = root / name
        d.mkdir(parents=True)
        for f in ["good.jpg", "out.jpg", "wait.jpg"]:
            jpeg(d / f)
        (d / "bad.JPG").write_bytes(b"invalid")
        for p in d.iterdir():
            before[p.relative_to(root)] = (p.read_bytes(), p.stat().st_ino)
    b = batch_for(root)
    r = organize(b)
    assert r.ok and r.moved == 4
    assert len(inventory(root).rows) == 4
    for d in [root / "Uno", root / "Dos"]:
        assert (d / "No exportadas/out.jpg").is_file()
        assert (d / "Errores/bad.JPG").read_bytes() == b"invalid"
        assert (d / "good.jpg").is_file() and (d / "wait.jpg").is_file()
    root = root.rename(tmp_path / "Otro")
    assert latest(root, True)
    result = undo(root, True)
    assert result.ok and result.moved == 4 and not latest(root, True)
    for name, data in before.items():
        assert ((root / name).read_bytes(), (root / name).stat().st_ino) == data


def test_approval_and_changed_file(tmp_path):
    p = jpeg(tmp_path / "out.jpg")
    jpeg(tmp_path / "good.jpg")
    b = batch_for(tmp_path)
    decide(b, b.rows[1], "apartar")
    with pytest.raises(ValueError):
        organize(b)
    approve(b)
    p.write_bytes(b"new")
    result = organize(b)
    assert not result.ok and result.moved == 0 and p.read_bytes() == b"new"


def test_conflicts(tmp_path):
    p = jpeg(tmp_path / "out.jpg")
    original = p.read_bytes()
    d = tmp_path / "No exportadas"
    d.mkdir()
    (d / "out.jpg").write_bytes(b"old")
    assert organize(batch_for(tmp_path)).moved == 1
    assert (d / "out.jpg").read_bytes() == b"old"
    p.write_bytes(b"new")
    assert not undo(tmp_path).ok and p.read_bytes() == b"new"
    p.rename(tmp_path / "keep.jpg")
    assert undo(tmp_path).moved == 1 and p.read_bytes() == original


def test_cancel_resume(tmp_path):
    for i in range(5):
        jpeg(tmp_path / f"{i}out.jpg", i)
    stop = Event()
    r = organize(batch_for(tmp_path), cancel=stop, progress=lambda *_: stop.set())
    assert not r.ok and r.moved == 1
    assert undo(tmp_path).moved == 1 and len(inventory(tmp_path).rows) == 5


def test_sd_read_only(tmp_path, monkeypatch):
    jpeg(tmp_path / "out.jpg")
    monkeypatch.setattr(volume, "internal_device", lambda: -1)
    b = batch_for(tmp_path)
    with pytest.raises(ValueError):
        organize(b)
    with pytest.raises(ValueError):
        undo(tmp_path)
    assert len(list(tmp_path.iterdir())) == 1


def test_symlink_directory(tmp_path):
    d = tmp_path / "input"
    d.mkdir()
    jpeg(d / "out.jpg")
    (d / "No exportadas").symlink_to(tmp_path, target_is_directory=True)
    assert not organize(batch_for(d)).ok
    assert (d / "out.jpg").exists() and not (tmp_path / "out.jpg").exists()


def test_corrupt_only(tmp_path):
    (tmp_path / "broken.jpg").write_bytes(b"bad")
    assert organize(batch_for(tmp_path)).moved == 1
    assert undo(tmp_path).moved == 1


def test_no_move(tmp_path):
    jpeg(tmp_path / "good.jpg")
    assert organize(batch_for(tmp_path)).moved == 0
    assert len(list(tmp_path.iterdir())) == 1


def test_modified_before_undo_and_unsafe_plan(tmp_path):
    import json

    jpeg(tmp_path / "out.jpg")
    assert organize(batch_for(tmp_path)).ok
    journal = tmp_path / latest(tmp_path)[0]
    moved = tmp_path / "No exportadas/out.jpg"
    moved.write_bytes(b"replaced")
    assert not undo(tmp_path).ok and moved.read_bytes() == b"replaced"
    records = json.loads(journal.read_text())
    records[0]["source"] = "../escape.jpg"
    journal.write_text(json.dumps(records))
    assert not undo(tmp_path).ok and not (tmp_path / "out.jpg").exists()


def test_only_most_recent_operation(tmp_path):
    jpeg(tmp_path / "aout.jpg")
    assert organize(batch_for(tmp_path)).ok
    jpeg(tmp_path / "bout.jpg")
    assert organize(batch_for(tmp_path)).ok
    assert undo(tmp_path).moved == 1
    assert (tmp_path / "bout.jpg").exists() and not (tmp_path / "aout.jpg").exists()
    assert undo(tmp_path).moved == 1 and not latest(tmp_path)


def test_reopen_and_undo(qtbot, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog, QMessageBox

    from raceframe.ui.__main__ import create_window

    jpeg(tmp_path / "out.jpg")
    jpeg(tmp_path / "good.jpg")
    w = create_window()
    qtbot.addWidget(w)
    w.source = tmp_path
    w.loaded(batch_for(tmp_path))
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.No)
    w.organize_button.click()
    assert w.worker is None and (tmp_path / "out.jpg").exists()
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.Yes)
    w.organize_button.click()
    qtbot.waitUntil(lambda: w.worker is None)
    assert (tmp_path / "No exportadas/out.jpg").exists()
    w.close()
    w2 = create_window()
    qtbot.addWidget(w2)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *_: str(tmp_path))
    w2.browse.click()
    assert w2.undo_organization.isEnabled()
    w2.undo_organization.click()
    qtbot.waitUntil(lambda: w2.worker is None)
    assert (tmp_path / "out.jpg").exists() and not latest(tmp_path)


def test_ui_sd(qtbot, tmp_path, monkeypatch):
    from raceframe.ui.__main__ import create_window

    monkeypatch.setattr(volume, "internal_device", lambda: None)
    jpeg(tmp_path / "out.jpg")
    w = create_window()
    qtbot.addWidget(w)
    w.source = tmp_path
    w.loaded(batch_for(tmp_path))
    assert w.run_button.isEnabled()
    assert not w.organize_button.isEnabled() and not w.undo_organization.isEnabled()


def test_missing_kept_alternative(tmp_path):
    kept = jpeg(tmp_path / "a.jpg")
    other = jpeg(tmp_path / "b.jpg")
    b = inventory(tmp_path)
    a, c = b.rows
    a.people = c.people = [{}]
    c.evidence = {"match": [(0, 0, [])]}
    c.reject(a, "similar")
    approve(b)
    kept.rename(tmp_path / "other.jpg")
    assert not organize(b).ok
    assert other.exists()


def test_recover_after_process_dies(tmp_path):
    import os
    import subprocess
    from pathlib import Path

    paths = [jpeg(tmp_path / f"{i}out.jpg", i) for i in range(3)]
    expected = [(p.stat().st_ino, p.read_bytes()) for p in paths]
    env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[2] / "src")}
    setup = """
import sys,os
from pathlib import Path
from raceframe import volume
from raceframe.organization import organize,undo
from raceframe.core.culling.session import inventory
from raceframe.core.culling.approval import approve,decide
root=Path(sys.argv[1])
if sys.platform!='darwin':volume.internal_device=lambda:root.stat().st_dev
"""
    crash = (
        setup
        + """
b=inventory(root)
for r in b.rows:decide(b,r,'apartar')
approve(b)
organize(b,progress=lambda *_:os._exit(77))
"""
    )
    result = subprocess.run([sys.executable, "-c", crash, str(tmp_path)], env=env, timeout=20)
    assert result.returncode == 77
    assert len(list(tmp_path.glob("*.jpg"))) == 2
    recover = setup + "\nresult=undo(root)\nassert result.ok and result.moved==1"
    subprocess.run([sys.executable, "-c", recover, str(tmp_path)], env=env, check=True, timeout=20)
    assert [(p.stat().st_ino, p.read_bytes()) for p in paths] == expected


def test_reject_symlink_and_reserved_folder(tmp_path):
    d = tmp_path / "eRRORES"
    d.mkdir()
    jpeg(d / "ignore.jpg")
    path = jpeg(tmp_path / "a.jpg")
    (tmp_path / "alias.jpg").symlink_to(path)
    assert len(inventory(tmp_path).rows) == 1
    with pytest.raises(ValueError):
        inventory(d)
