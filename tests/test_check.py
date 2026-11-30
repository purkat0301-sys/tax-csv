from decimal import Decimal
from pathlib import Path
from tax_csv.check import as_rate, audit

EX = Path(__file__).resolve().parents[1] / "examples"


def test_as_rate():
    assert as_rate(Decimal("20")) == Decimal("0.2")
    assert as_rate(Decimal("0.20")) == Decimal("0.20")
    assert as_rate(Decimal("1")) == Decimal("1")
    assert as_rate(Decimal("0")) == Decimal("0")


def test_clean():
    findings, summary = audit(EX / "lines-clean.csv")
    assert findings == []
    assert summary["rows"] == 2


def test_messy():
    findings, _ = audit(EX / "lines.csv")
    codes = {f.code for f in findings}
    assert "tax-mismatch" in codes
    assert "gross-mismatch" in codes
    assert "bad-rate" in codes
    assert "missing-tax" in codes
    tax = [f for f in findings if f.code == "tax-mismatch"][0]
    assert tax.key == "WIDGET-A"
    assert "20.00" in tax.message or "20.0" in tax.message
    gross = [f for f in findings if f.code == "gross-mismatch"][0]
    assert gross.key == "WIDGET-B"
    assert "60.00" in gross.message
