"""Tests for egyptian_national_id.

All ID numbers used here are SYNTHETIC: they are constructed in this
file with the library's own ``compute_check_digit`` and do not belong
to any real person.
"""

import contextlib
import datetime
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from egyptian_national_id import (
    GOVERNORATES,
    InvalidNationalIDError,
    compute_check_digit,
    is_valid,
    normalize,
    parse,
)
from egyptian_national_id.cli import main as cli_main

SRC_DIR = Path(__file__).resolve().parents[1] / "src"


def make_id(first_thirteen: str) -> str:
    """Build a synthetic full ID from its first 13 digits."""
    assert len(first_thirteen) == 13, first_thirteen
    return first_thirteen + str(compute_check_digit(first_thirteen))


# Born 2000-05-15, Cairo (01), serial 1235 -> digit 13 is 5 (odd) -> male.
MALE_CAIRO_ID = make_id("3000515011235")
# Born 1995-03-08, Luxor (29), serial 0422 -> digit 13 is 2 (even) -> female.
FEMALE_LUXOR_ID = make_id("2950308290422")


def to_arabic_indic_digits(text: str) -> str:
    return text.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def to_eastern_arabic_digits(text: str) -> str:
    return text.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


# ---------------------------------------------------------------- parse: valid


def test_parse_valid_male_cairo():
    result = parse(MALE_CAIRO_ID)
    assert result.number == MALE_CAIRO_ID
    assert result.birth_date == datetime.date(2000, 5, 15)
    assert result.governorate_code == "01"
    assert result.governorate_name_en == "Cairo"
    assert result.governorate_name_ar == "القاهرة"
    assert result.gender == "male"
    assert result.serial == "1235"
    assert result.check_digit == int(MALE_CAIRO_ID[-1])


def test_parse_valid_female_luxor():
    result = parse(FEMALE_LUXOR_ID)
    assert result.number == FEMALE_LUXOR_ID
    assert result.birth_date == datetime.date(1995, 3, 8)
    assert result.governorate_code == "29"
    assert result.governorate_name_en == "Luxor"
    assert result.governorate_name_ar == "الأقصر"
    assert result.gender == "female"
    assert result.serial == "0422"


def test_governorates_table():
    assert GOVERNORATES["01"] == ("Cairo", "القاهرة")
    assert GOVERNORATES["29"] == ("Luxor", "الأقصر")
    assert GOVERNORATES["88"] == ("Born Abroad", "مولود بالخارج")
    assert len(GOVERNORATES) == 28


def test_parse_int_input():
    result = parse(int(MALE_CAIRO_ID))
    assert result.number == MALE_CAIRO_ID


def test_parse_arabic_indic_digits():
    result = parse(to_arabic_indic_digits(FEMALE_LUXOR_ID))
    assert result.number == FEMALE_LUXOR_ID
    assert result.governorate_name_en == "Luxor"


def test_parse_eastern_arabic_digits():
    result = parse(to_eastern_arabic_digits(MALE_CAIRO_ID))
    assert result.number == MALE_CAIRO_ID


def test_parse_spaces_and_hyphens():
    spaced = f"{MALE_CAIRO_ID[:4]} {MALE_CAIRO_ID[4:8]}-{MALE_CAIRO_ID[8:]}"
    result = parse(spaced)
    assert result.number == MALE_CAIRO_ID


def test_normalize():
    assert normalize(to_arabic_indic_digits("0123")) == "0123"
    assert normalize(" 3000-5150 1123-55 ") == "30005150112355"
    assert normalize(123) == "123"


# --------------------------------------------------------------- parse: invalid


def test_wrong_length():
    with pytest.raises(InvalidNationalIDError):
        parse("123")
    with pytest.raises(InvalidNationalIDError):
        parse(MALE_CAIRO_ID + "0")
    assert not is_valid("123")
    assert not is_valid("")
    assert not is_valid(None)


def test_non_digit_characters():
    broken = MALE_CAIRO_ID[:5] + "A" + MALE_CAIRO_ID[6:]
    assert len(broken) == 14
    with pytest.raises(InvalidNationalIDError):
        parse(broken)
    assert not is_valid(broken)


def test_bad_century_digit():
    for century in "01459":
        broken = century + MALE_CAIRO_ID[1:]
        with pytest.raises(InvalidNationalIDError):
            parse(broken)
        assert not is_valid(broken)


def test_impossible_date_feb_30():
    # Encodes 2001-02-30, which does not exist.
    broken = make_id("3010230011235")
    with pytest.raises(InvalidNationalIDError):
        parse(broken)
    assert not is_valid(broken)


def test_future_birth_date():
    # Encodes 2099-01-01, safely in the future.
    broken = make_id("3990101011235")
    with pytest.raises(InvalidNationalIDError):
        parse(broken)
    assert not is_valid(broken)


def test_unknown_governorate_code():
    for code in ("99", "05"):
        broken = make_id("3000515" + code + "1235")
        with pytest.raises(InvalidNationalIDError):
            parse(broken)
        assert not is_valid(broken)


# ------------------------------------------------------------------- checksum


def test_checksum_ok_with_verify_enabled():
    result = parse(MALE_CAIRO_ID, verify_checksum=True)
    assert result.checksum_ok() is True
    assert is_valid(MALE_CAIRO_ID, verify_checksum=True)


def test_checksum_failure_when_last_digit_altered():
    altered = MALE_CAIRO_ID[:-1] + str((int(MALE_CAIRO_ID[-1]) + 1) % 10)
    # Structurally still fine: checksum verification is opt-in.
    result = parse(altered)
    assert result.checksum_ok() is False
    assert is_valid(altered)
    # ...but with verification enabled it must be rejected.
    with pytest.raises(InvalidNationalIDError):
        parse(altered, verify_checksum=True)
    assert not is_valid(altered, verify_checksum=True)


def test_compute_check_digit_input_validation():
    digit = compute_check_digit("3000515011235")
    assert isinstance(digit, int) and 0 <= digit <= 9
    with pytest.raises(InvalidNationalIDError):
        compute_check_digit("123")


# ------------------------------------------------------------------------ age


def test_age_calculation():
    result = parse(MALE_CAIRO_ID)  # born 2000-05-15
    assert result.age_on(datetime.date(2000, 5, 15)) == 0
    assert result.age_on(datetime.date(2020, 5, 14)) == 19
    assert result.age_on(datetime.date(2020, 5, 15)) == 20
    assert result.age_on(datetime.date(2020, 5, 16)) == 20
    assert result.age == result.age_on(datetime.date.today())
    with pytest.raises(ValueError):
        result.age_on(datetime.date(2000, 5, 14))


# ------------------------------------------------------------------------ CLI


def _run_cli_subprocess(*argv: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(SRC_DIR) + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "egyptian_national_id.cli", *argv],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def test_cli_json_smoke():
    completed = _run_cli_subprocess(FEMALE_LUXOR_ID, "--json")
    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["number"] == FEMALE_LUXOR_ID
    assert payload["birth_date"] == "1995-03-08"
    assert payload["governorate_code"] == "29"
    assert payload["governorate_name_en"] == "Luxor"
    assert payload["governorate_name_ar"] == "الأقصر"
    assert payload["gender"] == "female"
    assert payload["serial"] == "0422"
    assert payload["checksum_ok"] is True


def test_cli_human_readable_output():
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exit_code = cli_main([MALE_CAIRO_ID])
    assert exit_code == 0
    output = buffer.getvalue()
    assert MALE_CAIRO_ID in output
    assert "Cairo" in output
    assert "2000-05-15" in output
    assert "male" in output


def test_cli_invalid_id_exit_code_and_stderr():
    completed = _run_cli_subprocess("123")
    assert completed.returncode == 1
    assert "error" in completed.stderr.lower()
    assert completed.stdout == ""
