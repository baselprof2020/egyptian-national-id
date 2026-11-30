# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-11-30

### Added

- `parse()` returning a frozen `EgyptianNationalID` dataclass with birth
  date, governorate of birth (English and Arabic names), gender, serial
  number, and check digit.
- `is_valid()` (never raises) and `normalize()` accepting `str`/`int`
  input, Arabic-Indic and Eastern Arabic digits, spaces, and hyphens.
- Structural validation with clear `InvalidNationalIDError` messages for
  wrong length, non-digit characters, bad century digit, impossible or
  future birth dates, and unknown governorate codes.
- `GOVERNORATES` table covering all 28 governorate codes.
- Age calculation via the `age` property and `age_on(date)`.
- `compute_check_digit()` implementing the widely used, community
  reverse-engineered weighted mod-11 scheme. Checksum verification is
  opt-in (`verify_checksum=True`) and off by default, since the official
  algorithm is not published.
- Command-line tool `egyptian-national-id` with human-readable output,
  a `--json` mode, and exit codes 0 (valid) / 1 (invalid).
- English and Arabic READMEs, typed package (`py.typed`), and a pytest
  suite built entirely on synthetic ID numbers.
