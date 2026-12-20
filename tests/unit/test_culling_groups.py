from raceframe.core.culling.blinks import replacement
from tests.fixtures.culling import trio


def test_culling_groups():
    good, a, b = trio()
    assert replacement(a, good, True) and replacement(b, good, True)
    for alt in [a, b, good[:2], ["hidden", "open", "open"]]:
        assert not replacement(a, alt, True)
    assert not replacement(a, good, False)
