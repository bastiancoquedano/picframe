from threading import Event

from raceframe.core.culling.session import inventory
from tests.fixtures.culling import jpeg


def test_culling_inventory(tmp_path):
    assert not inventory(tmp_path).rows
    jpeg(tmp_path / "a.jpg", 1, 6)
    (tmp_path / "b").mkdir()
    jpeg(tmp_path / "b/a.jpg", 2)
    (tmp_path / "bad.jpg").write_bytes(b"bad")
    s = inventory(tmp_path)
    assert s.rows[0].size == (300, 180)
    assert len({x.sha for x in s.rows}) == 3 and s.counts["error"] == 1
    cancel = Event()
    cancel.set()
    s = inventory(tmp_path, cancel)
    assert not s.complete and s.counts["pendiente"] == 3
    assert len(list(tmp_path.iterdir())) == 3
