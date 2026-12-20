from raceframe.core.culling.invariants import reconcile
from raceframe.core.culling.models import Row


def test_culling_cycles():
    a, b, c = (Row(str(i)) for i in range(3))
    a.reject(b, "similar")
    b.reject(a, "similar")
    c.reject(Row("absent"), "similar")
    reconcile([a, b, c])
    assert all(x.status == "revisar" and x.history and not x.alternative for x in [a, b, c])
