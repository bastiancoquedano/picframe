import shutil

from PIL import Image

from raceframe.core.culling.analysis import analyze
from raceframe.core.culling.approval import approve, decide, restore
from raceframe.core.models import Box, Detection
from raceframe.export.culling import export
from raceframe.imaging.vision_eyes import VisionEyes
from tests.fixtures.culling import jpeg


class Person:
    def detect(self, image):
        return (Detection(0, Box(0, 0, *image.size), 0.98),)


def test_exact_no_date(tmp_path):
    root = tmp_path / "in"
    root.mkdir()
    Image.new("RGB", (120, 240), "green").save(root / "a.jpg")
    shutil.copyfile(root / "a.jpg", root / "b.jpg")
    b = analyze(root, Person())
    a, copy = b.rows
    assert copy.alternative == a.name and copy.reason == "exacta"
    approve(b)
    folder, ok = export(b, tmp_path)
    assert ok and len(list(folder.glob("*.jpg"))) == 1
    restore(b, copy)
    assert b.counts == {"conservar": 2}
    b = analyze(root, Person())
    decide(b, b.rows[0], "apartar")
    assert b.rows[1].status == "revisar"


def test_suggestions_do_not_exclude(tmp_path):
    root = tmp_path / "in"
    root.mkdir()
    for i in range(2):
        path = jpeg(root / f"{i}.jpg", i)
        with Image.open(path) as im:
            ex = im.getexif()
        Image.new("RGB", (180, 300), (100 + 14 * i, 100, 100 + 14 * i)).save(path, exif=ex)
    assert analyze(root, Person()).counts == {"conservar": 2}
    b = analyze(root, Person(), suggestions=True)
    assert b.counts == {"conservar": 1, "revisar": 1}
    assert b.rows[1].evidence["candidate"] == b.rows[0].name
    approve(b)
    folder, ok = export(b, tmp_path)
    assert ok and len(list(folder.glob("*.jpg"))) == 2


def test_progressive_vision():
    calls = []
    v = VisionEyes.__new__(VisionEyes)

    def measure(image, box, fraction):
        calls.append(fraction)
        return "open" if fraction > 0.5 else None

    v.measure_region = measure
    assert v.measure(None, Box(0, 0, 200, 300)) == "open"
    assert calls == [0.48, 0.65]
    v.measure_region = lambda *_: "hidden"
    assert v.measure(None, Box(0, 0, 200, 300)) == "hidden"


def test_undo_with_dependent(qtbot, tmp_path):
    from raceframe.core.culling.models import Batch, Row
    from raceframe.ui.culling_view import CullingDialog

    a, b = Row("a", people=[{}]), Row("b", people=[{}])
    b.evidence = {"match": [(0, 0, [])]}
    b.reject(a, "similar")
    batch = Batch(tmp_path, [a, b], True)
    w = CullingDialog()
    qtbot.addWidget(w)
    w.loaded(batch)
    w.filters.setCurrentIndex(6)
    w.choose("apartar")
    assert b.status == "revisar"
    w.undo_button.click()
    assert a.status == "conservar" and b.alternative == "a" and b.status == "apartar"
    assert w.selected() is a and not batch.approval


def test_relaxed_motion_cannot_exclude(tmp_path):
    class Moving:
        x = 0

        def detect(self, im):
            self.x = 14 - self.x
            return (Detection(0, Box(self.x, 0, self.x + 120, 200), 0.99),)

    for i in range(2):
        jpeg(tmp_path / f"{i}.jpg", i)
    batch = analyze(tmp_path, Moving(), suggestions=True)
    assert batch.counts == {"conservar": 1, "revisar": 1}
    assert not batch.counts["apartar"]


def test_large_change_never_suggested(tmp_path):
    for i, color in enumerate(("red", "blue")):
        path = jpeg(tmp_path / f"{i}.jpg", i)
        with Image.open(path) as im:
            ex = im.getexif()
        Image.new("RGB", (180, 300), color).save(path, exif=ex)
    assert analyze(tmp_path, Person(), suggestions=True).counts == {"conservar": 2}
