from raceframe.core.culling.eyes import validated


def test_culling_eyes():
    assert not validated("vision", {})
    assert not validated("inactive", {})


def test_culling_simulated_blink(tmp_path):
    from raceframe.core.culling.analysis import analyze
    from raceframe.core.models import Box, Detection
    from tests.fixtures.culling import burst

    class Person:
        def detect(self, image):
            return (Detection(0, Box(8, 5, 170, 295), 0.98),)

    burst(tmp_path, 2)
    states = iter(["closed", "open"])
    b = analyze(tmp_path, Person(), eyes=lambda *_: next(states))
    assert b.rows[0].status == "revisar" and not b.counts["apartar"]


def test_culling_vision_cpu():
    import pytest

    pytest.importorskip("Vision")
    from PIL import Image

    from raceframe.core.models import Box
    from raceframe.imaging.vision_eyes import VisionEyes

    assert VisionEyes()(Image.new("RGB", (200, 400)), Box(0, 0, 200, 400)) == "hidden"
