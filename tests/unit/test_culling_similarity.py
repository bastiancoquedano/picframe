from PIL import Image, ImageDraw

from raceframe.core.culling.analysis import analyze
from raceframe.core.models import Box, Detection
from tests.fixtures.culling import burst


class Detector:
    def detect(self, image):
        return (Detection(0, Box(8, 5, 170, 295), 0.98),)


def test_culling_burst(tmp_path):
    paths = burst(tmp_path)
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            im.load()
            d = ImageDraw.Draw(im)
            d.rectangle((50, 60, 130, 160), "white")
            d.line((80, 160, [10, 10, 90, 150, 150][i], 290), "black", 20)
            if i == 4:
                d.line((75, 95, 95, 95), "gray", 1)
            im.save(p, quality=96, exif=im.getexif())
    b = analyze(tmp_path, Detector())
    assert [r.name for r in b.rows if r.status == "conservar"] == [
        "0000.jpg",
        "0002.jpg",
        "0004.jpg",
    ]
    assert b.rows[1].alternative == "0000.jpg" and b.rows[3].alternative == "0004.jpg"


def test_culling_no_person(tmp_path):
    burst(tmp_path)

    class Empty:
        def detect(self, image):
            return ()

    assert analyze(tmp_path, Empty()).counts["conservar"] == 5


def test_culling_nontransitive():
    from raceframe.core.culling.models import Row
    from raceframe.core.culling.similarity import select

    rows = [Row(str(i), people=[dict(sharp=3 - i, confidence=1)]) for i in range(3)]
    match = {"match": [(0, 0, [])]}
    select(rows, {0: [(1, match)], 1: [(0, match), (2, match)], 2: [(1, match)]})
    assert [x.status for x in rows] == ["conservar", "apartar", "conservar"]


def test_culling_crossing(tmp_path):
    class Twins:
        def detect(self, image):
            return Detector().detect(image) * 2

    burst(tmp_path, 2)
    assert analyze(tmp_path, Twins()).counts["conservar"] == 2


def test_culling_secondary_runner(tmp_path):
    class Group:
        def detect(self, image):
            return (*Detector().detect(image), Detection(1, Box(1, 1, 8, 20), 0.38))

    burst(tmp_path, 2)
    batch = analyze(tmp_path, Group())
    assert batch.counts == {"conservar": 2}
    assert all(r.protected and "ojos" not in r.reason for r in batch.rows)


def test_uncertain_eyes_and_hidden_eyes(tmp_path):
    burst(tmp_path, 2)
    batch = analyze(tmp_path, Detector(), eyes=lambda *_: "uncertain")
    assert batch.counts == {"conservar": 2}
    assert all(r.protected for r in batch.rows)
    assert analyze(tmp_path, Detector(), eyes=lambda *_: "hidden").counts["apartar"] == 1


def test_late_ambiguity_protects_both_ends(tmp_path, monkeypatch):
    burst(tmp_path, 3)
    matches = iter([[(0, 0, [0] * 4)], "ambiguous"])
    monkeypatch.setattr("raceframe.core.culling.analysis.associate", lambda *_: next(matches))
    batch = analyze(tmp_path, Detector())
    assert batch.counts == {"conservar": 3}
    assert batch.rows[0].protected and batch.rows[2].protected
