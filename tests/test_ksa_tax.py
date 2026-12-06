from datetime import datetime
from decimal import Decimal

import pytest

from ksa_tax import (
    add_vat,
    company_zakat,
    decode_zatca_qr,
    extract_vat,
    is_valid_vat_number,
    nisab,
    personal_zakat,
    zakat_rate,
    zatca_qr,
)


def test_add_vat():
    r = add_vat(100)
    assert (r.net, r.vat, r.gross) == (Decimal("100.00"), Decimal("15.00"), Decimal("115.00"))


def test_add_vat_rounding():
    assert add_vat("0.10").vat == Decimal("0.02")  # 0.015 rounds half-up


def test_extract_vat():
    r = extract_vat(115)
    assert (r.net, r.vat) == (Decimal("100.00"), Decimal("15.00"))


def test_extract_vat_sums_back():
    r = extract_vat("99.99")
    assert r.net + r.vat == r.gross


def test_negative_amount():
    with pytest.raises(ValueError):
        add_vat(-1)


@pytest.mark.parametrize(
    "number,ok",
    [
        ("300000000000003", True),
        ("310122393500003", True),
        ("100000000000003", False),
        ("30000000000000", False),
        ("30000000000000a", False),
        ("300000000000001", False),
    ],
)
def test_vat_number(number, ok):
    assert is_valid_vat_number(number) is ok


def test_rates():
    assert zakat_rate("hijri") == Decimal("0.025")
    assert zakat_rate("gregorian") == Decimal("0.025775")
    with pytest.raises(ValueError):
        zakat_rate("julian")


def test_nisab():
    assert nisab(300) == Decimal("25500.00")
    assert nisab(4, "silver") == Decimal("2380.00")


def test_personal_zakat_due():
    r = personal_zakat([30000, 20000], gold_price_per_gram=300, debts_due=10000)
    assert r.zakatable_wealth == Decimal("40000.00")
    assert r.due
    assert r.zakat == Decimal("1000.00")


def test_personal_zakat_below_nisab():
    r = personal_zakat([10000], gold_price_per_gram=300)
    assert not r.due
    assert r.zakat == Decimal("0.00")


def test_company_zakat_full_year():
    r = company_zakat(additions=1_000_000, deductions=600_000)
    assert r.zakat_base == Decimal("400000.00")
    assert r.zakat == Decimal("10310.00")


def test_company_zakat_profit_floor():
    r = company_zakat(additions=100_000, deductions=150_000, adjusted_net_profit=50_000)
    assert r.zakat_base == Decimal("50000.00")


def test_company_zakat_short_period():
    r = company_zakat(additions=365_000, deductions=0, days=73)
    assert r.zakat == Decimal("1881.58")


def test_zatca_qr_round_trip():
    qr = zatca_qr(
        "شركة المثال",
        "300000000000003",
        datetime(2026, 12, 7, 10, 30, 0),
        "115",
        "15",
    )
    assert decode_zatca_qr(qr) == {
        "seller_name": "شركة المثال",
        "vat_number": "300000000000003",
        "timestamp": "2026-12-07T10:30:00",
        "total_with_vat": "115.00",
        "vat_total": "15.00",
    }


def test_zatca_qr_known_value():
    qr = zatca_qr("Bobs Records", "310122393500003", "2022-04-25T15:30:00Z", "1000.00", "150.00")
    assert qr == (
        "AQxCb2JzIFJlY29yZHMCDzMxMDEyMjM5MzUwMDAwMwMUMjAyMi0wNC0yNVQxNTozMDowMFoE"
        "BzEwMDAuMDAFBjE1MC4wMA=="
    )


def test_zatca_qr_bad_vat_number():
    with pytest.raises(ValueError):
        zatca_qr("X", "123", "2026-01-01T00:00:00Z", 1, 0)
