import pytest

from raceframe.core.culling.approval import approve, current, restore
from raceframe.core.culling.models import Batch, Row
from tests.fixtures.culling import entries


def test_culling_approval(tmp_path):
    b = Batch(tmp_path, [Row(n, people=[{}]) for n in entries()])
    with pytest.raises(ValueError):
        approve(b)
    b.complete = True
    for r in b.rows[:400]:
        r.evidence = {"match": [(0, 0, [])]}
        r.reject(b.rows[-1], "similar")
    approve(b)
    assert current(b) and b.counts["apartar"] == 400
    restore(b, b.rows[0])
    assert not current(b) and b.counts["conservar"] == 2501
    approve(b)
    b.rows[-1].change("error")
    assert not current(b)
    with pytest.raises(ValueError):
        approve(b)
    assert b.counts["revisar"] == 399
