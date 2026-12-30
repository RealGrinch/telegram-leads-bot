"""Input validation and phone normalization for Russian numbers."""

from __future__ import annotations

import re

NAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё][A-Za-zА-Яа-яЁё\s\-]{0,78}[A-Za-zА-Яа-яЁё]$")
NON_DIGITS_RE = re.compile(r"\D+")


def normalize_name(raw: str) -> str | None:
    """Return a cleaned name or None if the value is not acceptable."""
    name = " ".join(raw.split())
    if len(name) < 2 or len(name) > 80:
        return None
    if not NAME_RE.fullmatch(name):
        return None
    return name


def normalize_phone(raw: str) -> str | None:
    """Normalize a Russian phone number to +7XXXXXXXXXX.

    Accepted inputs include +7, 8, 7 and 10-digit local numbers, with spaces,
    brackets and dashes. The national number must be 10 digits and cannot start
    with 0, 1 or 2.
    """
    digits = NON_DIGITS_RE.sub("", raw or "")
    if len(digits) == 11 and digits[0] in {"7", "8"}:
        national = digits[1:]
    elif len(digits) == 10:
        national = digits
    else:
        return None

    if len(national) != 10 or national[0] in {"0", "1", "2"}:
        return None
    return f"+7{national}"


def normalize_comment(raw: str | None) -> str | None:
    """Return a stripped comment, empty as None, or raise ValueError if too long."""
    if raw is None:
        return None
    comment = raw.strip()
    if not comment:
        return None
    if len(comment) > 1000:
        raise ValueError("comment is too long")
    return comment
