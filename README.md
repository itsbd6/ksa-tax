# ksa-tax

Saudi VAT, zakat and ZATCA e-invoice QR helpers for Python. No dependencies, exact `Decimal` money math.

مكتبة بايثون لحساب ضريبة القيمة المضافة السعودية، وتقدير الزكاة، وإنشاء رمز QR للفاتورة الإلكترونية حسب متطلبات هيئة الزكاة والضريبة والجمارك (ZATCA).

[![tests](https://github.com/itsbd6/ksa-tax/actions/workflows/tests.yml/badge.svg)](https://github.com/itsbd6/ksa-tax/actions/workflows/tests.yml)
![license](https://img.shields.io/badge/license-MIT-blue)

## Why / لماذا

Every Saudi store, POS, accounting tool and invoicing app has to compute 15% VAT, round it correctly to halalas, validate VAT numbers and print a ZATCA QR code. Most teams rewrite this by hand, often with float rounding bugs. `ksa-tax` puts it in one small, tested package.

كل متجر أو نظام نقاط بيع أو برنامج محاسبة في السعودية يحتاج يحسب ضريبة 15% ويقرّبها صح، ويتحقق من الرقم الضريبي، ويطبع رمز QR المعتمد من الهيئة. هذي المكتبة تجمع كل هذا في حزمة صغيرة ومختبرة.

## Install / التثبيت

```bash
pip install git+https://github.com/itsbd6/ksa-tax
```

## Command line / سطر الأوامر

```sh
ksa-tax vat 100
ksa-tax extract 115
# Both print: Net: 100.00  VAT: 15.00  Gross: 115.00

ksa-tax qr "Example Store" 300000000000003 2026-01-01T12:00:00Z 115 15
```

`qr` takes the seller name, VAT number, ISO 8601 timestamp, total including VAT
and VAT amount. It prints the Base64 payload so you can pipe it to a QR encoder.

## VAT / ضريبة القيمة المضافة

```python
from ksa_tax import add_vat, extract_vat, is_valid_vat_number

add_vat(100)        # VatBreakdown(net=100.00, vat=15.00, gross=115.00)
extract_vat(115)    # VatBreakdown(net=100.00, vat=15.00, gross=115.00)

is_valid_vat_number("310122393500003")  # True: 15 digits, starts and ends with 3
```

## ZATCA e-invoice QR / رمز QR للفاتورة الإلكترونية

```python
from datetime import datetime
from ksa_tax import zatca_qr, decode_zatca_qr

payload = zatca_qr(
    seller_name="شركة المثال",
    vat_number="300000000000003",
    timestamp=datetime(2026, 12, 7, 10, 30),
    total_with_vat="115.00",
    vat_total="15.00",
)
# Pass `payload` to any QR library, e.g. qrcode.make(payload)

decode_zatca_qr(payload)  # {'seller_name': 'شركة المثال', ...}
```

The payload is the Base64 TLV format (tags 1 to 5) required on simplified tax invoices.

## Zakat / الزكاة

```python
from ksa_tax import personal_zakat, company_zakat

# Individual: savings held for a year, gold at 300 SAR/gram
personal_zakat([30000, 20000], gold_price_per_gram=300, debts_due=10000)
# PersonalZakat(zakatable_wealth=40000.00, nisab=25500.00, due=True, zakat=1000.00)

# Company, Gregorian year (2.5775%)
company_zakat(additions=1_000_000, deductions=600_000)
# CompanyZakat(zakat_base=400000.00, rate=0.025775, days=365, zakat=10310.00)
```

| Calendar | Rate |
|---|---|
| Hijri year / سنة هجرية | 2.5% |
| Gregorian year / سنة ميلادية | 2.5775% (2.5% × 365 ÷ 354) |

Nisab uses 85 g of gold (or 595 g of silver).

## Disclaimer / تنبيه

Zakat results are estimates for planning and education. Official returns follow ZATCA's regulations and should be reviewed by a qualified professional.

نتائج الزكاة تقديرية للتخطيط والتعلّم فقط، والإقرار الرسمي يخضع لأنظمة الهيئة ويُراجع من مختص.

## Roadmap

- [x] Command-line tool (`ksa-tax vat 100`)
- [ ] Withholding tax rates
- [ ] Real estate transaction tax (5%)
- [ ] JavaScript/TypeScript port for npm

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). / المساهمات مرحب فيها.

## License

MIT
