"""Check tax and gross amounts against net and an optional rate."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

ALIASES = {
    "sku": ("sku", "item", "item_code", "product", "line", "id"),
    "net": ("net", "taxable", "subtotal", "net_amount", "ht", "ex_tax"),
    "tax": ("tax", "vat", "tax_amount", "vat_amount", "gst"),
    "gross": ("gross", "total", "gross_amount", "ttc", "inc_tax", "amount_gross"),
    "rate": ("rate", "tax_rate", "vat_rate", "gst_rate"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    key: str
    message: str

    def line(self) -> str:
        who = self.key or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None = None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(explicit.lower().replace(" ", "_"))
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def as_rate(raw: Decimal) -> Decimal:
    """Treat values above 1 as percentages (20 means 0.20). 1 means 100%."""
    if raw < 0:
        raise ValueError(f"rate is negative: {raw}")
    if raw > 100:
        raise ValueError(f"rate is above 100: {raw}")
    if raw > 1:
        return raw / Decimal("100")
    return raw


def audit(
    path: Path,
    *,
    net_col: str | None = None,
    tax_col: str | None = None,
    gross_col: str | None = None,
    rate_col: str | None = None,
    tolerance: Decimal = Decimal("0.01"),
) -> tuple[list[Finding], dict]:
    if tolerance < 0:
        raise ValueError("tolerance must be zero or positive")
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_net = _col(headers, ALIASES["net"], net_col)
        c_tax = _col(headers, ALIASES["tax"], tax_col)
        c_gross = _col(headers, ALIASES["gross"], gross_col)
        c_rate = _col(headers, ALIASES["rate"], rate_col)
        c_sku = _col(headers, ALIASES["sku"])
        if c_net is None or c_tax is None or c_gross is None:
            raise ValueError(f"{path}: need net, tax and gross columns")
        findings: list[Finding] = []
        rows = 0
        for i, rec in enumerate(reader, start=1):
            rows += 1
            sku = ((rec.get(c_sku) or "").strip() if c_sku else "") or f"row {i}"
            try:
                net = _dec(rec.get(c_net))
                tax = _dec(rec.get(c_tax))
                gross = _dec(rec.get(c_gross))
                raw_rate = _dec(rec.get(c_rate) if c_rate else None)
            except ValueError as e:
                findings.append(Finding("error", "bad-number", sku, f"{path.name} row {i}: {e}"))
                continue
            if net is None:
                findings.append(Finding("error", "missing-net", sku, f"{path.name} row {i}: net is empty"))
            if tax is None:
                findings.append(Finding("error", "missing-tax", sku, f"{path.name} row {i}: tax is empty"))
            if gross is None:
                findings.append(Finding("error", "missing-gross", sku, f"{path.name} row {i}: gross is empty"))
            rate = None
            if c_rate and (rec.get(c_rate) or "").strip():
                if raw_rate is None:
                    findings.append(Finding("error", "bad-number", sku, f"{path.name} row {i}: rate is empty"))
                else:
                    try:
                        rate = as_rate(raw_rate)
                    except ValueError as e:
                        findings.append(Finding("error", "bad-rate", sku, f"{path.name} row {i}: {e}"))
            if net is not None and tax is not None and rate is not None:
                expected_tax = net * rate
                if abs(expected_tax - tax) > tolerance:
                    findings.append(
                        Finding(
                            "error",
                            "tax-mismatch",
                            sku,
                            f"{path.name} row {i}: net {net} x rate {rate} = {expected_tax}, tax is {tax}",
                        )
                    )
            if net is not None and tax is not None and gross is not None:
                expected_gross = net + tax
                if abs(expected_gross - gross) > tolerance:
                    findings.append(
                        Finding(
                            "error",
                            "gross-mismatch",
                            sku,
                            f"{path.name} row {i}: net {net} + tax {tax} = {expected_gross}, gross is {gross}",
                        )
                    )
        summary = {
            "rows": rows,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
