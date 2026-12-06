"""Zakat (الزكاة) estimation helpers.

Rates
-----
* 2.5% for a Hijri (lunar) year.
* 2.5775% for a Gregorian year, i.e. 2.5% scaled by 365/354 days, as used by
  ZATCA for taxpayers whose financial year is Gregorian.

These functions give estimates for planning and education. Official zakat
returns follow ZATCA's Zakat Implementing Regulations and should be reviewed
by a qualified professional.
"""

from decimal import Decimal
from typing import Iterable, NamedTuple, Optional

from .vat import Number, round_sar, to_decimal

HIJRI_RATE = Decimal("0.025")
GREGORIAN_RATE = Decimal("0.025775")
GOLD_NISAB_GRAMS = Decimal("85")
SILVER_NISAB_GRAMS = Decimal("595")
GREGORIAN_YEAR_DAYS = 365
HIJRI_YEAR_DAYS = 354


def zakat_rate(calendar: str = "hijri") -> Decimal:
    """Return the zakat rate for a 'hijri' or 'gregorian' year."""
    cal = calendar.lower()
    if cal == "hijri":
        return HIJRI_RATE
    if cal == "gregorian":
        return GREGORIAN_RATE
    raise ValueError("calendar must be 'hijri' or 'gregorian'")


def nisab(price_per_gram: Number, metal: str = "gold") -> Decimal:
    """Nisab threshold in SAR given the current price per gram of gold or silver."""
    grams = {"gold": GOLD_NISAB_GRAMS, "silver": SILVER_NISAB_GRAMS}.get(metal.lower())
    if grams is None:
        raise ValueError("metal must be 'gold' or 'silver'")
    return round_sar(grams * to_decimal(price_per_gram))


class PersonalZakat(NamedTuple):
    zakatable_wealth: Decimal
    nisab: Decimal
    due: bool
    zakat: Decimal


def personal_zakat(
    assets: Iterable[Number],
    gold_price_per_gram: Number,
    debts_due: Number = 0,
    calendar: str = "hijri",
) -> PersonalZakat:
    """Estimate an individual's zakat on cash, savings and trade goods.

    assets: amounts held for a full year (cash, bank balances, trade goods, etc.)
    debts_due: debts currently due, deducted from wealth
    """
    wealth = sum((to_decimal(a) for a in assets), Decimal("0")) - to_decimal(debts_due)
    wealth = round_sar(max(wealth, Decimal("0")))
    threshold = nisab(gold_price_per_gram, "gold")
    due = wealth >= threshold
    amount = round_sar(wealth * zakat_rate(calendar)) if due else Decimal("0.00")
    return PersonalZakat(wealth, threshold, due, amount)


class CompanyZakat(NamedTuple):
    zakat_base: Decimal
    rate: Decimal
    days: int
    zakat: Decimal


def company_zakat(
    additions: Number,
    deductions: Number,
    adjusted_net_profit: Number = 0,
    calendar: str = "gregorian",
    days: Optional[int] = None,
) -> CompanyZakat:
    """Estimate company zakat with a simplified base.

    additions: total additions to the zakat base (equity, provisions, liabilities that fund
               non-current assets, etc.)
    deductions: total deductions (net fixed assets, qualifying long-term investments, etc.)
    adjusted_net_profit: the zakat base is not lower than adjusted net profit
    days: length of the period, for a short or long first year (defaults to a full year)
    """
    year_days = GREGORIAN_YEAR_DAYS if calendar.lower() == "gregorian" else HIJRI_YEAR_DAYS
    period = year_days if days is None else days
    if period <= 0:
        raise ValueError("days must be positive")
    base = to_decimal(additions) - to_decimal(deductions)
    base = max(base, to_decimal(adjusted_net_profit), Decimal("0"))
    base = round_sar(base)
    rate = zakat_rate(calendar)
    amount = round_sar(base * rate * Decimal(period) / Decimal(year_days))
    return CompanyZakat(base, rate, period, amount)
