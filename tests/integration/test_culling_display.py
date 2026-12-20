from PIL import Image
from PySide6.QtCore import Qt

from raceframe.core.culling.session import inventory
from raceframe.ui.__main__ import create_window


def test_large_review(qtbot, tmp_path):
    for i in range(2):
        ex = Image.Exif()
        ex[274] = 6 if i else 1
        Image.new("RGB", (2400, 1600), "gray").save(tmp_path / f"{i}.jpg", exif=ex)
    w = create_window()
    qtbot.addWidget(w)
    w.resize(1300, 900)
    w.show()
    w.activateWindow()
    b = inventory(tmp_path)
    w.loaded(b)
    qtbot.waitUntil(w.isActiveWindow)
    first = w.views[0][1]
    other = w.views[1][1]
    assert not other.isVisible()
    qtbot.waitUntil(lambda: first.width() > w.width() * 0.65)
    qtbot.waitUntil(lambda: first.pixmap().width() > 390)
    qtbot.keyClick(w, Qt.Key_F)
    qtbot.waitUntil(w.isFullScreen)
    qtbot.waitUntil(lambda: first.width() > w.width() * 0.9)
    assert not w.listing.isVisible() and w.actions["P"].isVisible()
    qtbot.keyClick(w, Qt.Key_Right)
    qtbot.waitUntil(lambda: first.pixmap().height() > first.pixmap().width())
    qtbot.keyClick(w, Qt.Key_Escape)
    qtbot.waitUntil(lambda: not w.isFullScreen())
    assert w.isVisible() and w.listing.isVisible() and w.selected() is b.rows[1]
    b.rows[0].reject(b.rows[1], "similar")
    w.refresh()
    qtbot.waitUntil(other.isVisible)
    qtbot.mouseDClick(first, Qt.LeftButton)
    qtbot.waitUntil(w.isFullScreen)
    assert other.isVisible()
    qtbot.keyClick(w, Qt.Key_P)
    assert b.rows[0].status == "conservar"
