"""Command-line interface for ``egyptian-national-id``.

Privacy: processing is fully local and offline. The number you pass is
parsed on your own machine only; nothing is sent anywhere.
"""

from __future__ import annotations

import argparse
import json
import sys

from .core import InvalidNationalIDError, parse


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="egyptian-national-id",
        description=(
            "Parse and validate an Egyptian national ID number. "
            "Privacy: processing is fully local/offline — the number is "
            "never sent anywhere."
        ),
    )
    parser.add_argument(
        "national_id",
        help="the 14-digit national ID number (Arabic digits, spaces and "
        "hyphens are accepted)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the breakdown as JSON instead of human-readable text",
    )
    parser.add_argument(
        "--verify-checksum",
        action="store_true",
        help="also verify the check digit using the unofficial, "
        "community reverse-engineered scheme (off by default)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the ``egyptian-national-id`` command.

    Returns 0 when the number is structurally valid, 1 when it is
    invalid (the reason is printed to stderr).
    """
    args = _build_parser().parse_args(argv)
    try:
        result = parse(args.national_id, verify_checksum=args.verify_checksum)
    except InvalidNationalIDError as exc:
        print(f"error: invalid Egyptian national ID: {exc}", file=sys.stderr)
        return 1

    if args.json:
        payload = {
            "number": result.number,
            "birth_date": result.birth_date.isoformat(),
            "age": result.age,
            "governorate_code": result.governorate_code,
            "governorate_name_en": result.governorate_name_en,
            "governorate_name_ar": result.governorate_name_ar,
            "gender": result.gender,
            "serial": result.serial,
            "check_digit": result.check_digit,
            "checksum_ok": result.checksum_ok(),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Number:          {result.number}")
        print(f"Birth date:      {result.birth_date.isoformat()}")
        print(f"Age:             {result.age}")
        print(
            "Governorate:     "
            f"{result.governorate_code} - {result.governorate_name_en} "
            f"({result.governorate_name_ar})"
        )
        print(f"Gender:          {result.gender}")
        print(f"Serial:          {result.serial}")
        print(f"Check digit:     {result.check_digit}")
        print(
            "Checksum:        "
            + (
                "ok (unofficial reverse-engineered scheme)"
                if result.checksum_ok()
                else "does not match the unofficial reverse-engineered scheme"
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
