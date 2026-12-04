import pytest

from dashboard.domain.currency import parse_currency


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Rp 55.000", 55000.0),
        ("Rp 1.234.567", 1234567.0),
        ("1,234,567.89", 1234567.89),
        ("1.234,56", 1234.56),
        ("12500", 12500.0),
        ("12,50", 12.5),
        ("-", 0.0),
        ("", 0.0),
        (None, 0.0),
        (42, 42.0),
        (7.5, 7.5),
    ],
)
def test_parse_currency(raw, expected):
    assert parse_currency(raw) == pytest.approx(expected)
