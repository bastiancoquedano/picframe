"""Prueba de inicio del paquete de selección con imágenes sintéticas."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from PySide6.QtWidgets import QApplication

from raceframe.organization import organize, undo
from raceframe.ui.__main__ import create_window
from raceframe.ui.culling_view import CullingDialog


def run_smoke(report_path):
    app = QApplication.instance() or QApplication([])
    window = create_window()
    window.showMaximized()
    app.processEvents()
    assert isinstance(window, CullingDialog) and window.browse.isVisible()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        window.source = root / "input"
        window.source.mkdir()
        for i in range(2):
            exif = Image.Exif()
            exif[306] = "2026:12:20 08:30:00"
            Image.new("RGB", (160, 240), "gray").save(window.source / f"{i}.jpg", exif=exif)
        window.controls()
        window.eyes.setChecked(True)
        window.more_pairs.setChecked(True)
        window.run_button.click()
        while window.worker:
            app.processEvents()
        assert window.batch and window.batch.counts["conservar"] == 2, window.info.text()
        assert window.batch.parameters["pipeline"] == "006"
        assert window.batch.rows[0].analysis_size == (160, 240)
        assert "Tiempo total" in window.timing.text() and "2/2" in window.timing.text()
        window.full_button.click()
        app.processEvents()
        assert window.isFullScreen() and not window.alternative_panel.isVisible()
        photo = window.views[0][1]
        photo.render_photo()
        assert photo.width() > window.width() * 0.9 and not photo.pixmap().isNull()
        window.full_button.click()
        app.processEvents()
        assert window.isMaximized()
        left, right = window.batch.rows
        left.evidence = {"candidate": right.name, "kind": "blink"}
        left.change("revisar", "Posible parpadeo")
        window.loaded(window.batch)
        app.processEvents()
        assert window.filters.count() == 4 and window.filters.tabText(1) == "Revisar (1)"
        assert window.only_left.isVisible()
        window.only_left.click()
        assert left.status == "conservar" and right.status == "apartar"
        window.undo_button.click()
        assert left.status == "revisar" and right.status == "conservar"
        window.actions["P"].click()
        window.filters.setCurrentIndex(0)
        window.actions["X"].click()
        window.undo_button.click()
        assert not window.batch.counts["apartar"]
        window.actions["X"].click()
        window.filters.setCurrentIndex(2)
        assert window.filters.tabText(2) == "Apartadas (1)"
        window.recover.click()
        assert window.filters.tabText(2) == "Apartadas (0)"
        window.undo_button.click()
        assert window.filters.tabText(2) == "Apartadas (1)"
        window.accept_batch.click()
        assert window.organize_button.isEnabled()
        result = organize(window.batch)
        assert result.ok and result.moved == 1
        assert len(list(window.source.glob("*.jpg"))) == 1
        assert len(list((window.source / "No exportadas").glob("*.jpg"))) == 1
        recovered = undo(window.source)
        assert recovered.ok and recovered.moved == 1
        assert len(list(window.source.glob("*.jpg"))) == 2
        Path(report_path).write_text(
            json.dumps(dict(selection=True, originals=2, moved=1, restored=1))
        )
        window.batch = None
    window.close()
