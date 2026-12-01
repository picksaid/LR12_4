import pytest

from regex_check import INVALID, VALID, is_valid


@pytest.mark.parametrize("value,expected", [(v, True) for v in VALID] + [(v, False) for v in INVALID])
def test_inn(value, expected):
    assert is_valid(value) is expected
