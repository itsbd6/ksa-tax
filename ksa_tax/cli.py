"""Command-line interface for VAT and e-invoice QR helpers."""

import argparse
from decimal import Decimal, DecimalException

from . import add_vat, extract_vat, zatca_qr


def _amount(value: str) -> Decimal:
    try:
        amount = Decimal(value)
    except DecimalException:
        raise argparse.ArgumentTypeError("expected a decimal amount") from None
    if not amount.is_finite():
        raise argparse.ArgumentTypeError("expected a finite amount")
    return amount


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ksa-tax")
    commands = parser.add_subparsers(dest="command", required=True)
    vat = commands.add_parser("vat", help="add VAT to a net amount")
    vat.add_argument("amount", type=_amount)
    extract = commands.add_parser("extract", help="split a gross amount into net and VAT")
    extract.add_argument("amount", type=_amount)
    qr = commands.add_parser("qr", help="print a Base64 ZATCA QR payload")
    qr.add_argument("seller_name")
    qr.add_argument("vat_number")
    qr.add_argument("timestamp", help="ISO 8601 invoice timestamp")
    qr.add_argument("total_with_vat", type=_amount)
    qr.add_argument("vat_total", type=_amount)

    args = parser.parse_args(argv)
    try:
        if args.command == "qr":
            print(zatca_qr(args.seller_name, args.vat_number, args.timestamp,
                           args.total_with_vat, args.vat_total))
        else:
            calculate = add_vat if args.command == "vat" else extract_vat
            result = calculate(args.amount)
            print(f"Net: {result.net:.2f}  VAT: {result.vat:.2f}  Gross: {result.gross:.2f}")
    except ValueError as exc:
        parser.error(str(exc))
    except DecimalException:
        parser.error("amount out of range")
