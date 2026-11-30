# How tax-csv was checked

The arithmetic is ordinary multiplication and addition, recomputed with `Decimal`.

- 100.00 x 20% is 20.00, and 100.00 + 20.00 is 120.00. The same identities hold when the rate is written as 0.20. `examples/lines-clean.csv` uses both forms. CI requires a clean report.
- `examples/lines.csv` writes 18.00 of tax on a 20% line, a gross of 55.00 where net plus tax is 60.00, a rate of 150, and an empty tax cell. The unit tests require those four codes, and CI diffs the full output.
- `as_rate(20)` is 0.2 and `as_rate(0.20)` is 0.20. A unit test requires both.

This is not a test against a live tax authority. Locale-specific decimal commas are not parsed in 0.1.0.
