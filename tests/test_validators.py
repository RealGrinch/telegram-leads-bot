"""Phone, name and comment validation."""

import pytest

from leads_bot.services.validators import normalize_comment, normalize_name, normalize_phone


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+7 999 123-45-67", "+79991234567"),
        ("+7(999)123-45-67", "+79991234567"),
        ("8 999 123 45 67", "+79991234567"),
        ("89991234567", "+79991234567"),
        ("79991234567", "+79991234567"),
        ("9991234567", "+79991234567"),
        ("+7 495 123-45-67", "+74951234567"),
        ("8-800-555-35-35", "+78005553535"),
    ],
)
def test_normalize_phone_accepts_russian_formats(raw: str, expected: str) -> None:
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "12345",
        "999123456",
        "+1 202 555 0143",
        "abcdefghij",
        "+7 099 123-45-67",
        "71234567890",
        "phone +79991234567 extra 000",
    ],
)
def test_normalize_phone_rejects_invalid_values(raw: str) -> None:
    assert normalize_phone(raw) is None


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Иван", "Иван"),
        ("  Анна-Мария  ", "Анна-Мария"),
        ("John Smith", "John Smith"),
        ("Ёлка", "Ёлка"),
    ],
)
def test_normalize_name_accepts_valid_names(raw: str, expected: str) -> None:
    assert normalize_name(raw) == expected


@pytest.mark.parametrize("raw", ["", "A", "И", "12345", "Иван_Петров", "-Иван", "Иван-"])
def test_normalize_name_rejects_invalid_names(raw: str) -> None:
    assert normalize_name(raw) is None


def test_normalize_comment_strips_and_allows_skip() -> None:
    assert normalize_comment(None) is None
    assert normalize_comment("   ") is None
    assert normalize_comment("  Нужен бот  ") == "Нужен бот"


def test_normalize_comment_rejects_too_long_text() -> None:
    with pytest.raises(ValueError, match="too long"):
        normalize_comment("x" * 1001)
