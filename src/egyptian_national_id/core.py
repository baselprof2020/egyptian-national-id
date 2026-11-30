"""Core parsing and validation logic for Egyptian national ID numbers.

An Egyptian national ID number is 14 digits long::

    C YYMMDD GG SSSS K
    | |      |  |    |
    | |      |  |    +- check digit (14th digit)
    | |      |  +------ serial number (digits 10-13); digit 13 encodes gender
    | |      +--------- governorate of birth code (digits 8-9)
    | +--------------- date of birth, 2-digit year / month / day (digits 2-7)
    +------------------ century digit: 2 = 1900-1999, 3 = 2000-2099 (digit 1)

Check digit honesty note
------------------------
The official check-digit algorithm is **not published** by the Egyptian
authorities. This module implements the widely used, community
reverse-engineered weighted mod-11 scheme (weights
``[2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2]`` over digits 1-13,
``check = 11 - (sum mod 11)``, with 10 and 11 mapped to 0). Because the
scheme is unofficial, checksum verification is **opt-in**: it is disabled
by default in :func:`parse` and :func:`is_valid` so the library never
falsely rejects a genuine ID over an unofficial checksum.

Privacy note: everything here is pure, local, offline computation.
No data is ever sent anywhere.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

__all__ = [
    "GOVERNORATES",
    "InvalidNationalIDError",
    "EgyptianNationalID",
    "normalize",
    "compute_check_digit",
    "parse",
    "is_valid",
]

# Governorate codes: code -> (name in English, name in Arabic).
GOVERNORATES: dict[str, tuple[str, str]] = {
    "01": ("Cairo", "القاهرة"),
    "02": ("Alexandria", "الإسكندرية"),
    "03": ("Port Said", "بورسعيد"),
    "04": ("Suez", "السويس"),
    "11": ("Damietta", "دمياط"),
    "12": ("Dakahlia", "الدقهلية"),
    "13": ("Sharqia", "الشرقية"),
    "14": ("Qalyubia", "القليوبية"),
    "15": ("Kafr El Sheikh", "كفر الشيخ"),
    "16": ("Gharbia", "الغربية"),
    "17": ("Monufia", "المنوفية"),
    "18": ("Beheira", "البحيرة"),
    "19": ("Ismailia", "الإسماعيلية"),
    "21": ("Giza", "الجيزة"),
    "22": ("Beni Suef", "بني سويف"),
    "23": ("Faiyum", "الفيوم"),
    "24": ("Minya", "المنيا"),
    "25": ("Asyut", "أسيوط"),
    "26": ("Sohag", "سوهاج"),
    "27": ("Qena", "قنا"),
    "28": ("Aswan", "أسوان"),
    "29": ("Luxor", "الأقصر"),
    "31": ("Red Sea", "البحر الأحمر"),
    "32": ("New Valley", "الوادي الجديد"),
    "33": ("Matrouh", "مطروح"),
    "34": ("North Sinai", "شمال سيناء"),
    "35": ("South Sinai", "جنوب سيناء"),
    "88": ("Born Abroad", "مولود بالخارج"),
}

_CENTURY_BASE = {"2": 1900, "3": 2000}

# Weights for the (unofficial, reverse-engineered) check-digit scheme,
# applied to digits 1-13.
_CHECK_WEIGHTS = (2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2)

# Translation table: Arabic-Indic digits (U+0660-U+0669) and Eastern
# Arabic / Persian digits (U+06F0-U+06F9) -> ASCII digits.
_DIGIT_TRANSLATION: dict[int, str] = {}
for _i in range(10):
    _DIGIT_TRANSLATION[0x0660 + _i] = str(_i)  # ٠-٩
    _DIGIT_TRANSLATION[0x06F0 + _i] = str(_i)  # ۰-۹
del _i


class InvalidNationalIDError(ValueError):
    """Raised when a value is not a structurally valid Egyptian national ID."""


def normalize(value: str | int) -> str:
    """Return ``value`` as a cleaned string of characters.

    Accepts ``str`` or ``int``. Arabic-Indic digits (٠-٩) and Eastern
    Arabic digits (۰-۹) are converted to ASCII digits, and spaces and
    hyphens are removed.

    This function only *cleans* the input; it does not check the length
    or the structure. Use :func:`parse` for full validation.

    Raises:
        InvalidNationalIDError: if ``value`` is not a ``str`` or ``int``.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise InvalidNationalIDError(
            f"national ID must be a string or integer, got {type(value).__name__}"
        )
    text = str(value).translate(_DIGIT_TRANSLATION)
    return text.replace(" ", "").replace("-", "").strip()


def compute_check_digit(first_thirteen: str) -> int:
    """Compute the expected check digit for the first 13 digits of an ID.

    Uses the widely used, community reverse-engineered weighted mod-11
    scheme (see the module docstring). The official algorithm is not
    published, so treat the result as a best-effort, unofficial value.

    Args:
        first_thirteen: exactly the first 13 digits of the ID (Arabic
            digits, spaces and hyphens are tolerated via :func:`normalize`).

    Returns:
        The expected check digit, an ``int`` between 0 and 9.

    Raises:
        InvalidNationalIDError: if the input is not exactly 13 digits.
    """
    digits = normalize(first_thirteen)
    if len(digits) != 13:
        raise InvalidNationalIDError(
            f"compute_check_digit needs exactly 13 digits, got {len(digits)}"
        )
    if not digits.isdigit():
        raise InvalidNationalIDError(
            "compute_check_digit needs digits only, "
            f"got non-digit characters in {first_thirteen!r}"
        )
    total = sum(int(d) * w for d, w in zip(digits, _CHECK_WEIGHTS))
    check = 11 - (total % 11)
    if check in (10, 11):
        check = 0
    return check


@dataclass(frozen=True)
class EgyptianNationalID:
    """A parsed, structurally valid Egyptian national ID number."""

    #: The normalized 14-digit number.
    number: str
    #: Date of birth decoded from the number.
    birth_date: datetime.date
    #: Two-digit governorate of birth code, e.g. ``"29"``.
    governorate_code: str
    #: Governorate name in English, e.g. ``"Luxor"``.
    governorate_name_en: str
    #: Governorate name in Arabic, e.g. ``"الأقصر"``.
    governorate_name_ar: str
    #: ``"male"`` if digit 13 is odd, ``"female"`` if it is even.
    gender: str
    #: Serial digits (digits 10-13).
    serial: str
    #: The 14th digit of the number, as given.
    check_digit: int

    def checksum_ok(self) -> bool:
        """Return True if the check digit matches the computed one.

        Note: the check-digit scheme is unofficial / reverse-engineered
        (see the module docstring), so a ``False`` result does not by
        itself prove that a real-world ID is invalid.
        """
        return compute_check_digit(self.number[:13]) == self.check_digit

    def age_on(self, on_date: datetime.date) -> int:
        """Return the person's age in whole years on ``on_date``.

        Raises:
            ValueError: if ``on_date`` is before the date of birth.
        """
        if isinstance(on_date, datetime.datetime):
            on_date = on_date.date()
        if on_date < self.birth_date:
            raise ValueError(
                f"date {on_date.isoformat()} is before birth date "
                f"{self.birth_date.isoformat()}"
            )
        years = on_date.year - self.birth_date.year
        if (on_date.month, on_date.day) < (self.birth_date.month, self.birth_date.day):
            years -= 1
        return years

    @property
    def age(self) -> int:
        """Age in whole years as of today."""
        return self.age_on(datetime.date.today())


def parse(value: str | int, *, verify_checksum: bool = False) -> EgyptianNationalID:
    """Parse and validate an Egyptian national ID number.

    Args:
        value: the 14-digit number, as ``str`` or ``int``. Arabic-Indic
            or Eastern Arabic digits, spaces and hyphens are accepted.
        verify_checksum: when True, also require the check digit to
            match the (unofficial, reverse-engineered) computed value.
            Off by default so genuine IDs are never rejected over an
            unofficial checksum.

    Returns:
        An :class:`EgyptianNationalID` instance.

    Raises:
        InvalidNationalIDError: with a clear reason for each failure
            mode: wrong length, non-digit characters, bad century
            digit, impossible or future birth date, unknown governorate
            code, or (only when ``verify_checksum=True``) a check-digit
            mismatch.
    """
    number = normalize(value)

    if len(number) != 14:
        raise InvalidNationalIDError(
            f"national ID must be exactly 14 digits, got {len(number)}"
        )
    if not number.isdigit():
        bad = sorted({ch for ch in number if not ch.isdigit()})
        raise InvalidNationalIDError(
            "national ID must contain digits only, "
            f"found non-digit character(s): {', '.join(bad)}"
        )

    century_digit = number[0]
    if century_digit not in _CENTURY_BASE:
        raise InvalidNationalIDError(
            f"invalid century digit {century_digit!r}: "
            "must be '2' (born 1900-1999) or '3' (born 2000-2099)"
        )
    year = _CENTURY_BASE[century_digit] + int(number[1:3])
    month = int(number[3:5])
    day = int(number[5:7])
    try:
        birth_date = datetime.date(year, month, day)
    except ValueError:
        raise InvalidNationalIDError(
            f"impossible birth date encoded in ID: {year:04d}-{month:02d}-{day:02d}"
        ) from None
    if birth_date > datetime.date.today():
        raise InvalidNationalIDError(
            f"birth date encoded in ID is in the future: {birth_date.isoformat()}"
        )

    governorate_code = number[7:9]
    if governorate_code not in GOVERNORATES:
        raise InvalidNationalIDError(
            f"unknown governorate code: {governorate_code!r}"
        )
    governorate_name_en, governorate_name_ar = GOVERNORATES[governorate_code]

    serial = number[9:13]
    gender = "male" if int(number[12]) % 2 == 1 else "female"
    check_digit = int(number[13])

    result = EgyptianNationalID(
        number=number,
        birth_date=birth_date,
        governorate_code=governorate_code,
        governorate_name_en=governorate_name_en,
        governorate_name_ar=governorate_name_ar,
        gender=gender,
        serial=serial,
        check_digit=check_digit,
    )

    if verify_checksum and not result.checksum_ok():
        raise InvalidNationalIDError(
            "check digit mismatch: ID ends with "
            f"{check_digit}, computed check digit is "
            f"{compute_check_digit(number[:13])} "
            "(unofficial reverse-engineered scheme)"
        )
    return result


def is_valid(value: object, *, verify_checksum: bool = False) -> bool:
    """Return True if ``value`` is a structurally valid national ID.

    Never raises: any parsing problem simply returns False.
    See :func:`parse` for the meaning of ``verify_checksum``.
    """
    try:
        parse(value, verify_checksum=verify_checksum)  # type: ignore[arg-type]
    except Exception:
        return False
    return True
