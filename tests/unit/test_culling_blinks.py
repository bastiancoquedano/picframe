from raceframe.core.culling.blinks import replacement


def test_culling_blinks():
    assert replacement(["closed"], ["open"], True)
    for status in ["hidden", "uncertain", "closed"]:
        assert not replacement(["closed"], [status], True)
    assert not replacement(["closed"], ["open"], False)
