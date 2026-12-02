<p align="center">
  <img src="logo.webp" width="200" alt="egyptian-national-id logo">
</p>

# egyptian-national-id

[![tests](https://github.com/baselprof2020/egyptian-national-id/actions/workflows/tests.yml/badge.svg)](https://github.com/baselprof2020/egyptian-national-id/actions)
[![PyPI version](https://img.shields.io/pypi/v/egyptian-national-id.svg)](https://pypi.org/project/egyptian-national-id/)
[![Python versions](https://img.shields.io/pypi/pyversions/egyptian-national-id.svg)](https://pypi.org/project/egyptian-national-id/)
[![Downloads](https://img.shields.io/pypi/dm/egyptian-national-id)](https://pypi.org/project/egyptian-national-id/)

Parse and validate Egyptian national ID numbers (الرقم القومي) in Python —
**fully local, offline, and with zero runtime dependencies**.

[اقرأني بالعربية](README.ar.md)

> All example numbers in this documentation are **synthetic** (constructed
> for illustration and tests). They do not belong to any real person.

## Features

- Parse a 14-digit Egyptian national ID into its components: birth date,
  governorate of birth (English + Arabic names), gender, and serial number.
- Structural validation with clear error messages for each failure mode:
  wrong length, non-digit characters, bad century digit, impossible or
  future birth date, and unknown governorate code.
- Accepts Arabic-Indic digits (٠١٢٣٤٥٦٧٨٩), Eastern Arabic digits
  (۰۱۲۳۴۵۶۷۸۹), and input with spaces or hyphens.
- Age calculation (`age` property and `age_on(date)`).
- A small command-line tool: `egyptian-national-id`.
- Typed (`py.typed`), Python ≥ 3.9, MIT licensed.

## ⚠️ Honest note about the check digit

The official check-digit algorithm is **not published** by the Egyptian
authorities. This library implements the widely used, community
**reverse-engineered** weighted mod-11 scheme (weights
`[2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2]` over digits 1–13,
`check = 11 − (sum mod 11)`, with 10 and 11 mapped to 0).

Because that scheme is unofficial, **checksum verification is opt-in and
off by default**: `parse()` and `is_valid()` never reject an ID over the
checksum unless you pass `verify_checksum=True`. A checksum mismatch
therefore does *not* by itself prove that a real-world ID is invalid.

## Installation

```bash
pip install egyptian-national-id
```

Or from source:

```bash
git clone https://github.com/baselprof2020/egyptian-national-id.git
cd egyptian-national-id
pip install -e .
```

## Quick start

```python
from egyptian_national_id import parse, is_valid, InvalidNationalIDError

# Synthetic example number (not a real person's ID)
nid = parse("29503082904221")

print(nid.birth_date)           # 1995-03-08
print(nid.governorate_name_en)  # Luxor
print(nid.governorate_name_ar)  # الأقصر
print(nid.gender)               # female
print(nid.age)                  # age as of today

print(is_valid("29503082904221"))                        # True
print(is_valid("123"))                                   # False
print(is_valid("29503082904221", verify_checksum=True))  # True (opt-in)

# Arabic-Indic digits, spaces and hyphens are accepted:
print(parse("٢٩٥٠٣٠٨٢٩٠٤٢٢١").governorate_name_en)  # Luxor
print(parse("2950 3082-9042 21").number)            # 29503082904221

try:
    parse("29503089904221")  # governorate code 99 does not exist
except InvalidNationalIDError as exc:
    print(exc)  # unknown governorate code: '99'
```

## What a number encodes

| Digits | Meaning |
| ------ | ------- |
| 1 | Century: `2` = born 1900–1999, `3` = born 2000–2099 |
| 2–7 | Birth date (`YYMMDD`) |
| 8–9 | Governorate of birth code (e.g. `01` Cairo, `29` Luxor, `88` born abroad) |
| 10–13 | Serial number; digit 13 encodes gender (odd = male, even = female) |
| 14 | Check digit (see the honesty note above) |

`parse()` returns a frozen `EgyptianNationalID` dataclass with the fields
`number`, `birth_date`, `governorate_code`, `governorate_name_en`,
`governorate_name_ar`, `gender`, `serial`, and `check_digit`, plus the
properties/methods `age`, `age_on(date)`, and `checksum_ok()`.

## Command-line usage

```bash
$ egyptian-national-id 29503082904221
Number:          29503082904221
Birth date:      1995-03-08
Age:             31
Governorate:     29 - Luxor (الأقصر)
Gender:          female
Serial:          0422
Check digit:     1
Checksum:        ok (unofficial reverse-engineered scheme)

$ egyptian-national-id 29503082904221 --json
{
  "number": "29503082904221",
  "birth_date": "1995-03-08",
  "age": 31,
  "governorate_code": "29",
  "governorate_name_en": "Luxor",
  "governorate_name_ar": "الأقصر",
  "gender": "female",
  "serial": "0422",
  "check_digit": 1,
  "checksum_ok": true
}

$ egyptian-national-id 123
error: invalid Egyptian national ID: national ID must be exactly 14 digits, got 3
# (exit code 1)
```

Add `--verify-checksum` to also enforce the (unofficial) check digit.
Exit code is `0` for a structurally valid number and `1` for an invalid
one, with the reason printed to stderr.

## Privacy

Processing is **fully local and offline**. This library has no network
code and no dependencies; a national ID number you parse never leaves
your machine. (As with any sensitive personal data, avoid logging real
ID numbers in your own applications.)

## Deliberately not included

This library validates and parses numbers. It does **not** generate or
fabricate full national ID numbers. (`compute_check_digit` exists only
because validation needs it.)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and pull requests
are welcome — please never post a real person's national ID in an
issue, a test, or an example; construct synthetic numbers instead.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Mahmoud.
