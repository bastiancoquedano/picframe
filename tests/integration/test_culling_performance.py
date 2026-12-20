from hashlib import sha256
from threading import Event

from PIL import Image

from raceframe.core.culling.analysis import analyze
from raceframe.core.models import Box, Detection
from tests.fixtures.culling import burst


class Spy:
    def __init__(self):
        self.sizes = []
        self.calls = 0

    def detect(self, im):
        self.sizes.append(im.size)
        return (Detection(0, Box(0, 0, *im.size), 0.99),)

    def eyes(self, im, box):
        self.calls += 1
        return "open"


def photo(path, second, color="gray", orientation=1):
    ex = Image.Exif()
    ex[274] = orientation
    ex[306] = f"2026:12:20 08:30:{second:02}"
    Image.new("RGB", (3200, 2400), color).save(path, exif=ex)


def test_no_inference_without_neighbors(tmp_path):
    photo(tmp_path / "a.jpg", 0)
    photo(tmp_path / "b.jpg", 4)
    Image.new("RGB", (100, 200)).save(tmp_path / "c.jpg")
    spy = Spy()
    b = analyze(tmp_path, spy, eyes=spy.eyes)
    assert b.complete and not spy.sizes and not spy.calls
    assert b.counts == {"conservar": 3}
    assert all(r.sha == sha256(r.item.path.read_bytes()).hexdigest() for r in b.rows)


def test_vision_is_lazy_and_once_per_candidate(tmp_path):
    burst(tmp_path, 3)
    photo(tmp_path / "z.jpg", 1, "blue")
    spy = Spy()
    b = analyze(tmp_path, spy, eyes=spy.eyes)
    assert spy.calls == 3 and b.counts["apartar"] == 2
    assert b.rows[-1].status == "conservar"


def test_no_vision_on_different_postures(tmp_path):
    photo(tmp_path / "a.jpg", 0, "red")
    photo(tmp_path / "b.jpg", 0, "blue")
    spy = Spy()
    b = analyze(tmp_path, spy, eyes=spy.eyes)
    assert not spy.calls and b.counts == {"conservar": 2}
    assert all(max(size) < 3200 for size in spy.sizes)


def test_full_size_confirmation(tmp_path):
    for x in "ab":
        photo(tmp_path / f"{x}.jpg", 0, orientation=6)
    spy = Spy()
    b = analyze(tmp_path, spy, eyes=spy.eyes)
    assert spy.sizes[0][0] < 2400 and spy.sizes[-1] == (2400, 3200)
    assert spy.calls == 2 and b.counts["apartar"] == 1

    class Changed(Spy):
        def detect(self, im):
            return () if im.height == 3200 else super().detect(im)

    spy = Changed()
    assert analyze(tmp_path, spy, eyes=spy.eyes).counts == {"conservar": 2}
    assert not spy.calls


def test_cancel_queued_reads(tmp_path):
    burst(tmp_path, 25)
    stop = Event()

    def watch(i, n):
        if i > n // 2:
            stop.set()

    b = analyze(tmp_path, Spy(), cancel=stop, progress=watch)
    assert not b.complete and not b.approval


def test_corrupt_no_neighbor(tmp_path):
    path = tmp_path / "broken.jpg"
    photo(path, 0)
    path.write_bytes(path.read_bytes()[:-500])
    b = analyze(tmp_path, Spy())
    assert b.counts == {"error": 1}


def test_serial_parallel_and_no_vision(tmp_path):
    burst(tmp_path, 5)
    spy = Spy()
    batches = [analyze(tmp_path, spy, workers=w) for w in (1, 2)]

    def signature(batch):
        return [(r.sha, r.name, r.status, r.alternative) for r in batch.rows]

    assert signature(batches[0]) == signature(batches[1])
    assert not spy.calls


def test_confirmation_progress_and_cancellation(tmp_path):
    burst(tmp_path, 4)
    phases = []
    stop = Event()

    def phase(label, i, n):
        phases.append(label)
        if label == "Vision":
            stop.set()

    spy = Spy()
    b = analyze(tmp_path, spy, eyes=spy.eyes, cancel=stop, phase=phase)
    assert "Confirmando" in phases and "Vision" in phases
    assert not b.complete and not spy.calls


def test_ui_confirmation_counter(qtbot, tmp_path):
    from raceframe.ui.__main__ import create_window

    burst(tmp_path, 3)
    dialog = create_window()
    qtbot.addWidget(dialog)
    dialog.source = tmp_path
    dialog.detector_factory = lambda *_: Spy()
    phases = []
    receive = dialog.confirmation_progress

    def record(args):
        phases.append(args)
        receive(args)

    dialog.confirmation_progress = record
    dialog.run()
    qtbot.waitUntil(lambda: dialog.worker is None, timeout=10000)
    assert phases[-1] == ("Confirmando", 3, 3)
    assert dialog.progress.value() == 100
    assert "Tiempo total" in dialog.timing.text()
    assert dialog.batch.counts["apartar"] == 2
