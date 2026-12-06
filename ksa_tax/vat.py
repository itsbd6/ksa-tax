"""Saudi VAT (ضريبة القيمة المضافة) helpers.

The standard VAT rate in the Kingdom of Saudi Arabia is 15% (since July 2020).
All money math uses Decimal and rounds half-up to 2 decimal places (halalas).
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import NamedTuple, Union

Number = Union[int, float, str, Decimal]

VAT_RATE = Decimal("0.15")
_CENT = Decimal("0.01")


def to_decimal(value: Number) -> Decimal:
    """Convert a number to Decimal safely (floats go through str to avoid binary noise)."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        return Decimal(str(value))
    return Decimal(value)


def round_sar(value: Number) -> Decimal:
    """Round an amount to 2 decimal places (halalas), half-up."""
    return to_decimal(value).quantize(_CENT, rounding=ROUND_HALF_UP)


class VatBreakdown(NamedTuple):
    net: Decimal
    vat: Decimal
    gross: Decimal


def add_vat(net: Number, rate: Number = VAT_RATE) -> VatBreakdown:
    """Add VAT to a net (VAT-exclusive) amount.

    >>> add_vat(100)
    VatBreakdown(net=Decimal('100.00'), vat=Decimal('15.00'), gross=Decimal('115.00'))
    """
    net_d = round_sar(net)
    if net_d < 0:
        raise ValueError("amount must not be negative")
    vat = round_sar(net_d * to_decimal(rate))
    return VatBreakdown(net_d, vat, net_d + vat)


def extract_vat(gross: Number, rate: Number = VAT_RATE) -> VatBreakdown:
    """Split a gross (VAT-inclusive) amount into net and VAT.

    >>> extract_vat(115)
    VatBreakdown(net=Decimal('100.00'), vat=Decimal('15.00'), gross=Decimal('115.00'))
    """
    gross_d = round_sar(gross)
    if gross_d < 0:
        raise ValueError("amount must not be negative")
    rate_d = to_decimal(rate)
    vat = round_sar(gross_d * rate_d / (1 + rate_d))
    return VatBreakdown(gross_d - vat, vat, gross_d)


def is_valid_vat_number(vat_number: str) -> bool:
    """Check the format of a Saudi VAT registration number (الرقم الضريبي).

    A Saudi VAT number is 15 digits that start and end with the digit 3.
    This checks the format only; it does not confirm registration with ZATCA.
    """
    if not isinstance(vat_number, str):
        return False
    s = vat_number.strip()
    return len(s) == 15 and s.isdigit() and s[0] == "3" and s[-1] == "3"
