"""CSV export tests."""

from leads_bot.db.models import Lead
from leads_bot.services.export import CSV_HEADERS, leads_to_csv, leads_to_csv_bytes


def _lead(**overrides: object) -> Lead:
    payload = {
        "id": 1,
        "user_id": 42,
        "username": "ivan",
        "full_name": "Иван Петров",
        "phone": "+79991234567",
        "service": "telegram_bot",
        "comment": "Нужен бот, срочно",
        "created_at": "2026-12-30T07:00:00+00:00",
    }
    payload.update(overrides)
    return Lead(**payload)  # type: ignore[arg-type]


def test_csv_contains_header_and_lead_row() -> None:
    csv_text = leads_to_csv([_lead()])
    lines = csv_text.strip().splitlines()
    assert lines[0] == ",".join(CSV_HEADERS)
    assert "Иван Петров" in lines[1]
    assert "+79991234567" in lines[1]
    assert "telegram_bot" in lines[1]
    assert "Telegram-бот" in lines[1]


def test_csv_escapes_commas_and_quotes() -> None:
    csv_text = leads_to_csv([_lead(comment='Нужен бот, "срочно"')])
    assert '"Нужен бот, ""срочно"""' in csv_text


def test_empty_export_still_has_header() -> None:
    csv_text = leads_to_csv([])
    assert csv_text.strip() == ",".join(CSV_HEADERS)


def test_csv_bytes_include_excel_bom() -> None:
    payload = leads_to_csv_bytes([_lead(username=None, comment=None)])
    assert payload.startswith(b"\xef\xbb\xbf")
    decoded = payload.decode("utf-8-sig")
    assert "Иван Петров" in decoded
    assert decoded.splitlines()[1].endswith(",")
