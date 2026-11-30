> **Need to check that the tax on an invoice line still equals net times the rate, and that net plus tax still equals gross, before you post it? Start here.**
> tax-csv reads net, tax and gross columns, optionally a rate, and recomputes the two identities with `Decimal`. It does not file a return, and it does not look up a statutory rate.

<div align="center">

# tax-csv

**Does tax still equal net times the rate, and does net plus tax still equal gross?**

[![CI](https://github.com/purkat0301-sys/tax-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/tax-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="tax-csv reporting a tax amount that does not match net times the rate, and a gross that does not match net plus tax" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A line can still show 18.00 of tax when 20% of 100.00 is 20.00, or a gross that was typed in and no longer equals net plus tax. tax-csv is a local arithmetic check on that CSV.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/tax-csv

tax-csv lines.csv
tax-csv lines.csv --tolerance 0.01
```

Default columns (with aliases): `net` / `taxable` / `subtotal`, `tax` / `vat`, `gross` / `total`, optional `rate` / `tax_rate` / `vat_rate`, optional `sku`. A rate above 1 is treated as a percentage (`20` means `0.20`); `1` means 100%.

## What it checks

| Code | Meaning |
|---|---|
| `tax-mismatch` | `net x rate` differs from `tax` by more than `--tolerance` (default 0.01). Checked only when a rate is present |
| `gross-mismatch` | `net + tax` differs from `gross` by more than `--tolerance` |
| `missing-net`, `missing-tax`, `missing-gross`, `bad-number` | A required cell is empty or not a number |
| `bad-rate` | The rate is negative or above 100 |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/tax-csv
- run: tax-csv lines.csv
```

## Limitations

- Thousands separators are stripped; a decimal comma is not treated as a decimal in 0.1.0 (normalise first, for example with [locale-sniff](https://github.com/purkat0301-sys/locale-sniff)).
- This is not a VAT return, a jurisdiction table, or a rounding-rule engine. Compound, exempt and reverse-charge cases are not modelled.
- Tested on made-up files, not on a live billing extract.

## Compared with other options

[amt-csv](https://github.com/purkat0301-sys/amt-csv) checks `qty x unit_price` and a document total. tax-csv checks the tax identities on a line. A GitHub search on 2026-12-01 found VAT-number and tax-import tools, not a zero-dependency Python CLI for this arithmetic. Related: [ccy-decimals](https://github.com/purkat0301-sys/ccy-decimals), [einvoice-csv](https://github.com/purkat0301-sys/einvoice-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
