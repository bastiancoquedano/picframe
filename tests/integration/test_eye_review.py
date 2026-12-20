from raceframe.core.culling.analysis import analyze
from raceframe.core.models import Box, Detection
from tests.fixtures.culling import burst


class Scene:
    n = 0

    def detect(self, image):
        self.n += 1
        main = Detection(0, Box(5, 10, 125, 280), 0.91)
        if self.n % 2:
            return (main, Detection(1, Box(134, 10, 158, 30), 0.78))
        return (main,)


class Eyes:
    def __init__(self, left="possible"):
        self.answers = iter([left, "open"])

    def __call__(self, image, box):
        return "hidden"

    def review(self, image, box):
        return next(self.answers)


def test_incidental_background(tmp_path):
    burst(tmp_path, 2)
    b = analyze(tmp_path, Scene(), eyes=Eyes())
    assert b.counts == {"revisar": 1, "conservar": 1}
    assert b.rows[0].evidence["candidate"] == b.rows[1].name
    assert b.stats["vision"] == 2
    for state in ("uncertain", "hidden", "open"):
        assert not analyze(tmp_path, Scene(), eyes=Eyes(state)).counts["revisar"]
    assert not analyze(tmp_path, Scene()).counts["revisar"]


def test_no_background_shortcut_for_group():
    from raceframe.core.culling.eye_review import principal

    assert (
        principal(
            [
                {"pos": [0.4, 0.5, 0.7, 0.3], "score": 0.9},
                {"pos": [0.7, 0.5, 0.6, 0.3], "score": 0.8},
            ]
        )
        is None
    )


def test_eye_review_rechecks_principal_after_confirmation(tmp_path):
    from threading import Event

    from raceframe.core.culling.eye_review import suggest_blinks
    from raceframe.core.culling.models import Row

    group = [
        {"pos": [0.42, 0.6, 0.7, 0.2], "score": 0.85},
        {"pos": [0.65, 0.6, 0.7, 0.3], "score": 0.85},
    ]
    rows = [Row("left", people=group), Row("right", people=group)]
    suggest_blinks(tmp_path, rows, [(0, 1)], Eyes(), Event(), lambda *_: None)
    assert all(r.comparable for r in rows)
