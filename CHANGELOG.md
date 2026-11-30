# Changelog

## 0.1.0 - 2026-12-01

- Check that tax equals net times an optional rate, and that net plus tax equals gross, within `--tolerance` (default 0.01).
- A rate above 1 is treated as a percentage. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
