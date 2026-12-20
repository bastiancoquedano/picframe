from raceframe.core.culling.models import Row
from raceframe.core.culling.windows import neighbors


def test_culling_window():
    rows = [Row(str(i), time=i / 100) for i in range(40)] + [Row("later", time=900), Row("unknown")]
    pairs = list(neighbors(rows, 1, 16))
    assert (15, 16) in pairs and (1, 18) not in pairs and max(b for a, b in pairs) == 39
