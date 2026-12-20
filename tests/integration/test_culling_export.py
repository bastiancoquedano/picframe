from threading import Event

import pytest

from raceframe.core.culling.approval import approve, restore
from raceframe.core.culling.session import inventory
from raceframe.export.culling import export
from tests.fixtures.culling import entries, jpeg


def test_culling_copy(tmp_path):
    root = tmp_path / "in"
    root.mkdir()
    data = jpeg(root / "0000.jpg").read_bytes()
    for name in entries()[1:]:
        (root / name).write_bytes(data)
    b = inventory(root)
    for row in b.rows:
        row.people = [{}]
    for row in b.rows[:400]:
        row.evidence = {"match": [(0, 0, [])]}
        row.reject(b.rows[-1], "similar")
    restore(b, b.rows[0])
    approve(b)
    with pytest.raises(ValueError):
        export(b, root / "inside")
    folder, ok = export(b, tmp_path / "out")
    assert ok and len(list(folder.glob("*.jpg"))) == 2501
    assert all(p.read_bytes() == data for p in folder.glob("*.jpg"))
    assert (folder / "seleccion.json").exists()
    assert len(list(root.iterdir())) == 2900


def test_culling_changed(tmp_path):
    root = tmp_path / "in"
    root.mkdir()
    p = jpeg(root / "a.jpg")
    (root / "sub").mkdir()
    jpeg(root / "sub/a.jpg")
    b = inventory(root)
    approve(b)
    folder, ok = export(b, tmp_path)
    assert ok and len(list(folder.glob("*.jpg"))) == 2
    stop = Event()
    stop.set()
    assert not export(b, tmp_path, stop)[1]
    approve(b)
    p.write_bytes(b"changed")
    assert not export(b, tmp_path)[1] and not b.approval


def test_culling_failure_audit(tmp_path, monkeypatch):
    import json

    from raceframe.export import culling

    root = tmp_path / "in"
    root.mkdir()
    jpeg(root / "a.jpg")
    jpeg(root / "b.jpg")
    b = inventory(root)
    a, other = b.rows
    a.people = other.people = [{}]
    a.evidence = {"match": [(0, 0, [])]}
    a.reject(other, "similar")
    approve(b)

    def fail(*args, **kwargs):
        raise OSError("sin espacio")

    monkeypatch.setattr(culling, "publish", fail)
    folder, ok = export(b, tmp_path)
    assert not ok and a.status == "revisar" and not b.approval
    data = json.loads((folder / "seleccion.json").read_text())
    assert data["archivos"][0]["history"][-2][0] == "apartar"
    approve(b)
    monkeypatch.setattr(json, "dump", fail)
    with pytest.raises(RuntimeError, match="incompleta"):
        export(b, tmp_path)
    assert not b.approval


def test_manual_choice(tmp_path):
    from raceframe.core.culling.approval import decide

    root = tmp_path / "in"
    root.mkdir()
    jpeg(root / "a.jpg")
    jpeg(root / "b.jpg")
    b = inventory(root)
    a, other = b.rows
    a.people = other.people = [{}]
    a.evidence = {"match": [(0, 0, [])]}
    a.reject(other, "similar")
    decide(b, other, "apartar")
    assert a.status == "revisar"
    approve(b)
    folder, ok = export(b, tmp_path)
    assert ok and (folder / "a.jpg").exists() and not (folder / "b.jpg").exists()
    assert (root / "b.jpg").exists()
