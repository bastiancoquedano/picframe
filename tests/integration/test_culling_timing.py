from raceframe.ui.culling_view import CullingDialog
from raceframe.ui.timing import AnalysisClock, duration
from tests.fixtures.culling import burst


def test_two_pass_timing():
    clock = AnalysisClock(100)
    assert duration(3661) == "1:01:01"
    assert "Preparando" in clock.text(101)
    clock.advance(30, 200, 110)
    assert "30/100" in clock.text(110)
    assert "fotos/s" not in clock.text(110)
    clock.advance(100, 200, 120)
    clock.advance(120, 200, 130)
    assert "20/100" in clock.text(130)
    assert "2,0 fotos/s" in clock.text(130)
    assert "00:40" in clock.text(130)
    assert "00:30" in clock.text(130)
    assert "00:40" in clock.text(140)
    assert "100/100" in clock.finish(150, "Listo", 100)
    assert "2,0 fotos/s" in clock.finish(150, "Listo", 100)


def test_timing_ui(qtbot, tmp_path):
    d = CullingDialog()
    qtbot.addWidget(d)
    burst(tmp_path, 3)
    d.source = tmp_path

    class Detector:
        def detect(self, image):
            return ()

    d.detector_factory = lambda *_: Detector()
    d.run()
    qtbot.waitUntil(lambda: d.worker is None, timeout=10000)
    text = d.timing.text()
    assert "Tiempo total" in text and "3/3" in text
    assert d.progress.value() == 100
    d.approve()
    d.start(lambda *_: (tmp_path, True), d.copied)
    qtbot.waitUntil(lambda: d.worker is None)
    assert text == d.timing.text()
    d.run()
    d.cancel()
    qtbot.waitUntil(lambda: d.worker is None)
    assert "Cancelado" in d.timing.text() and not d.ticker.isActive()

    def fail(*args):
        raise RuntimeError("fallo")

    d.detector_factory = fail
    d.run()
    qtbot.waitUntil(lambda: d.worker is None)
    assert "Interrumpido" in d.timing.text() and not d.ticker.isActive()
