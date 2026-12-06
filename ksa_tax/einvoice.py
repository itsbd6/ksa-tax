"""ZATCA e-invoice (الفاتورة الإلكترونية) QR code payload.

Simplified tax invoices must carry a QR code whose content is a Base64 string of
TLV (Tag-Length-Value) fields:

    1 seller name, 2 VAT registration number, 3 invoice timestamp (ISO 8601),
    4 invoice total including VAT, 5 VAT total

This module builds and decodes that string. It does not draw the QR image; pass
the string to any QR library (for example `qrcode`).
"""

import base64
from datetime import datetime
from typing import Dict, Union

from .vat import Number, is_valid_vat_number, round_sar

_TAG_NAMES = {
    1: "seller_name",
    2: "vat_number",
    3: "timestamp",
    4: "total_with_vat",
    5: "vat_total",
}


def _tlv(tag: int, value: str) -> bytes:
    data = value.encode("utf-8")
    if len(data) > 255:
        raise ValueError(f"field {tag} is longer than 255 bytes")
    return bytes([tag, len(data)]) + data


def zatca_qr(
    seller_name: str,
    vat_number: str,
    timestamp: Union[datetime, str],
    total_with_vat: Number,
    vat_total: Number,
    validate: bool = True,
) -> str:
    """Return the Base64 TLV string for a ZATCA simplified-invoice QR code."""
    if validate and not is_valid_vat_number(vat_number):
        raise ValueError("vat_number must be 15 digits starting and ending with 3")
    ts = timestamp.isoformat() if isinstance(timestamp, datetime) else str(timestamp)
    payload = b"".join(
        [
            _tlv(1, seller_name),
            _tlv(2, vat_number),
            _tlv(3, ts),
            _tlv(4, f"{round_sar(total_with_vat):.2f}"),
            _tlv(5, f"{round_sar(vat_total):.2f}"),
        ]
    )
    return base64.b64encode(payload).decode("ascii")


def decode_zatca_qr(qr_base64: str) -> Dict[str, str]:
    """Decode a ZATCA TLV Base64 string back into its fields."""
    raw = base64.b64decode(qr_base64)
    out: Dict[str, str] = {}
    i = 0
    while i < len(raw):
        if i + 2 > len(raw):
            raise ValueError("truncated TLV data")
        tag, length = raw[i], raw[i + 1]
        value = raw[i + 2 : i + 2 + length]
        if len(value) != length:
            raise ValueError("truncated TLV data")
        out[_TAG_NAMES.get(tag, f"tag_{tag}")] = value.decode("utf-8")
        i += 2 + length
    return out
