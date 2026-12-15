import pytest

from ksa_tax import decode_zatca_qr
from ksa_tax.cli import main


@pytest.mark.parametrize("command, amount", [("vat", "100"), ("extract", "115")])
def test_vat_breakdown(command, amount, capsys):
    main([command, amount])
    assert capsys.readouterr().out == "Net: 100.00  VAT: 15.00  Gross: 115.00\n"


def test_qr(capsys):
    main(["qr", "متجر تجريبي", "300000000000003", "2026-01-01T12:00:00Z", "115", "15"])
    assert decode_zatca_qr(capsys.readouterr().out.strip()) == {
        "seller_name": "متجر تجريبي",
        "vat_number": "300000000000003",
        "timestamp": "2026-01-01T12:00:00Z",
        "total_with_vat": "115.00",
        "vat_total": "15.00",
    }


@pytest.mark.parametrize("args", [
    [],
    ["vat", "-1"],
    ["extract", "oops"],
    ["vat", "1e100"],
    ["qr", "Store", "invalid", "2026-01-01T12:00:00Z", "115", "15"],
    ["qr", "Store", "300000000000003", "2026-01-01T12:00:00Z", "115", "NaN"],
])
def test_invalid_input(args, capsys):
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error:" in captured.err
