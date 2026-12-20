import pytest
from PySide6.QtCore import Qt

from raceframe.core.culling.session import inventory
from raceframe.export.culling import export
from raceframe.ui.culling_view import CullingDialog
from tests.fixtures.culling import jpeg


@pytest.mark.parametrize(("key", "expected"), [("1", [0]), ("2", [0, 1]), ("3", [1])])
def test_pair_export(qtbot, tmp_path, key, expected):
    root = tmp_path / "in"
    root.mkdir()
    originals = [jpeg(root / f"IMG_{i:04}.jpg", i).read_bytes() for i in (452, 453)]
    batch = inventory(root)
    a, b = batch.rows
    a.evidence = {"candidate": b.name, "kind": "blink"}
    a.change("revisar", "Posible parpadeo")
    w = CullingDialog()
    qtbot.addWidget(w)
    w.loaded(batch)
    w.show()
    w.activateWindow()
    qtbot.waitUntil(w.isActiveWindow)
    assert w.only_left.isVisible()
    qtbot.keyClick(w, getattr(Qt, "Key_" + key))
    assert not batch.counts["revisar"]
    w.approve()
    folder, ok = export(batch, tmp_path)
    assert ok
    assert [p.read_bytes() for p in sorted(folder.glob("*.jpg"))] == [
        originals[i] for i in expected
    ]
    assert [p.read_bytes() for p in sorted(root.glob("*.jpg"))] == originals
    w.undo_button.click()
    assert a.status == "revisar" and b.status == "conservar" and not batch.approval
    assert w.selected() is a


def test_choose_left_restores_dependents(qtbot, tmp_path):
    from raceframe.core.culling.models import Batch, Row

    a, b, c = [Row(n, people=[{}]) for n in "abc"]
    for r in (a, c):
        r.evidence = {"match": [(0, 0, [])]}
        r.reject(b, "similar")
    batch = Batch(tmp_path, [a, b, c], True)
    w = CullingDialog()
    qtbot.addWidget(w)
    w.loaded(batch)
    w.only_left.click()
    assert [r.status for r in batch.rows] == ["conservar", "apartar", "revisar"]
    w.undo_button.click()
    assert a.alternative == c.alternative == "b" and b.status == "conservar"


@pytest.mark.parametrize("tab", [0, 1])
def test_click_left_and_check_export(qtbot, tmp_path, tab):
    root = tmp_path / "in"
    root.mkdir()
    for i in [452, 453]:
        jpeg(root / f"IMG_{i:04}.JPG", i)
    batch = inventory(root)
    a, b = batch.rows
    a.evidence = {"candidate": b.name}
    a.change("revisar", "Posible parpadeo")
    w = CullingDialog()
    qtbot.addWidget(w)
    w.loaded(batch)
    w.show()
    w.filters.setCurrentIndex(tab)
    qtbot.mouseClick(w.only_left, Qt.LeftButton)
    assert (a.status, b.status) == ("conservar", "apartar")
    assert w.selected() is not b
    assert a.name in w.info.text() and b.name in w.info.text()
    w.filters.setCurrentIndex(0)
    assert "Apartada" in w.listing.item(1).text()
    w.approve()
    folder, ok = export(batch, tmp_path)
    assert ok and [f.name for f in folder.glob("*.JPG")] == [a.name]
    w.undo_button.click()
    assert w.selected() is a and w.other is b
