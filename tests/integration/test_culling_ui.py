import pytest

from raceframe import volume
from raceframe.core.culling.models import Batch, Row
from raceframe.ui.culling_view import CullingDialog
from tests.fixtures.culling import entries


@pytest.fixture(autouse=True)
def internal_for_controls(monkeypatch):
    monkeypatch.setattr(volume, "allowed", lambda path: True)


def test_culling_ui(qtbot, tmp_path):
    d = CullingDialog()
    qtbot.addWidget(d)
    b = Batch(tmp_path, [Row(n, people=[{}]) for n in entries()], True)
    for r in b.rows[:400]:
        r.evidence = {"match": [(0, 0, [])]}
        r.reject(b.rows[-1], "similar")
    d.loaded(b)
    assert d.listing.count() == 400
    d.recover.click()
    assert d.listing.count() == 399
    d.accept_batch.click()
    assert d.organize_button.isEnabled() and not list(tmp_path.iterdir())
    d.recover.click()
    assert not d.organize_button.isEnabled()


def test_culling_worker_lifecycle(qtbot, tmp_path):
    from raceframe.core.models import Box, Detection
    from raceframe.ui.window import MainWindow
    from tests.fixtures.culling import burst

    class Person:
        def detect(self, image):
            return (Detection(0, Box(5, 5, 175, 295), 0.99),)

    burst(tmp_path)
    parent = MainWindow(detector_factory=lambda *_: Person())
    qtbot.addWidget(parent)
    parent.set_source(tmp_path)
    d = CullingDialog(parent)
    qtbot.addWidget(d)
    d.run()
    worker = d.worker
    d.start(None, None)
    assert worker is d.worker
    qtbot.waitUntil(lambda: d.worker is None, timeout=10000)
    assert d.listing.count() == 4 and d.batch.complete
    d.run()
    d.cancel()
    qtbot.waitUntil(lambda: d.worker is None, timeout=10000)
    assert not d.batch.complete and not d.accept_batch.isEnabled()


def test_culling_entry_visible(qtbot):
    from raceframe.ui.window import MainWindow

    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    assert "Prueba 004" in window.windowTitle()
    assert window.culling_button.isVisible()
    assert window.culling_button.isEnabled()
    assert "Selección de ráfagas" in window.culling_button.text()


def test_review_493(qtbot, tmp_path):
    from PySide6.QtCore import Qt

    d = CullingDialog()
    qtbot.addWidget(d)
    b = Batch(tmp_path, [Row(n) for n in entries(493)], True)
    for row in b.rows[:81]:
        row.change("revisar", "Detección incierta")
    d.loaded(b)
    d.show()
    d.activateWindow()
    qtbot.waitUntil(d.isActiveWindow)
    assert d.listing.count() == 81
    qtbot.keyClick(d, Qt.Key_P)
    assert d.selected() is b.rows[1] and b.counts["revisar"] == 80
    qtbot.keyClick(d, Qt.Key_X)
    assert d.selected() is b.rows[2] and b.counts["apartar"] == 1
    qtbot.keyClick(d, Qt.Key_U)
    assert d.selected() is b.rows[3] and b.counts["revisar"] == 79
    qtbot.keyClick(d, Qt.Key_Left)
    assert d.selected() is b.rows[2]
    d.accept_batch.click()
    assert d.organize_button.isEnabled()
    d.filters.setCurrentIndex(2)
    d.recover.click()
    assert not d.organize_button.isEnabled() and b.counts["apartar"] == 0


def test_standalone_selection(qtbot, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog

    from raceframe.ui.__main__ import create_window
    from tests.fixtures.culling import burst

    class Detector:
        def detect(self, image):
            return ()

    burst(tmp_path, 3)
    d = create_window()
    qtbot.addWidget(d)
    d.show()
    assert isinstance(d, CullingDialog) and not d.parent()
    assert not d.run_button.isEnabled()
    d.detector_factory = lambda *_: Detector()
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *_: str(tmp_path))
    d.browse.click()
    d.run_button.click()
    qtbot.waitUntil(lambda: d.worker is None, timeout=10000)
    assert d.listing.count() == 3 and d.actions["P"].isEnabled()
    d.actions["P"].click()
    assert d.listing.count() == 3 and d.selected() is d.batch.rows[1]


def test_four_filters(qtbot, tmp_path):
    w = CullingDialog()
    qtbot.addWidget(w)
    rows = [Row(str(i), people=[{}]) for i in range(5)]
    rows[1].change("revisar", "Posible parpadeo")
    rows[2].reject(rows[0], "similar")
    rows[3].change("apartar", "Manual")
    rows[3].manual_exclusion = True
    rows[4].change("error", "JPEG ilegible")
    w.loaded(Batch(tmp_path, rows, True))

    def labels():
        return [w.filters.tabText(i) for i in range(w.filters.count())]

    assert labels() == ["Todas (5)", "Revisar (1)", "Apartadas (2)", "Errores (1)"]
    assert w.visible == [rows[1]]
    w.filters.setCurrentIndex(2)
    assert w.visible == rows[2:4]
    w.recover.click()
    assert w.visible == [rows[3]] and labels()[2] == "Apartadas (1)"
    assert "3" in w.summary.text()
    w.undo_button.click()
    assert labels()[2] == "Apartadas (2)"
    w.filters.setCurrentIndex(3)
    assert w.visible == [rows[4]]
    w.filters.setCurrentIndex(0)
    assert w.visible == rows
