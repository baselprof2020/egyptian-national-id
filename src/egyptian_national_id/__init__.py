"""Parse and validate Egyptian national ID numbers.

Fully local and offline: nothing is ever sent anywhere.

Quick start::

    >>> from egyptian_national_id import parse, is_valid
    >>> is_valid("30005150112350")  # synthetic example, not a real ID
    True

Note: the official check-digit algorithm is not published. This
library implements the widely used community reverse-engineered
scheme, and checksum verification is opt-in (off by default) so a
genuine ID is never falsely rejected because of it. See
:mod:`egyptian_national_id.core` for details.
"""

from .core import (
    GOVERNORATES,
    EgyptianNationalID,
    InvalidNationalIDError,
    compute_check_digit,
    is_valid,
    normalize,
    parse,
)

__version__ = "0.1.0"

__all__ = [
    "GOVERNORATES",
    "EgyptianNationalID",
    "InvalidNationalIDError",
    "__version__",
    "compute_check_digit",
    "is_valid",
    "normalize",
    "parse",
]
