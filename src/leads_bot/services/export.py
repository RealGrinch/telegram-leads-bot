"""CSV export for stored leads."""

from __future__ import annotations

import csv
import io
from collections.abc import Sequence

from leads_bot.db.models import Lead
from leads_bot.texts import service_title

CSV_HEADERS = (
    "id",
    "created_at",
    "user_id",
    "username",
    "full_name",
    "phone",
    "service",
    "service_title",
    "comment",
)


def leads_to_csv(leads: Sequence[Lead]) -> str:
    """Serialize leads to a UTF-8 CSV document with a header row."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_HEADERS)
    for lead in leads:
        writer.writerow(
            [
                lead.id,
                lead.created_at,
                lead.user_id,
                lead.username or "",
                lead.full_name,
                lead.phone,
                lead.service,
                service_title(lead.service),
                lead.comment or "",
            ]
        )
    return buffer.getvalue()


def leads_to_csv_bytes(leads: Sequence[Lead]) -> bytes:
    """Return CSV bytes with a BOM so Excel opens Cyrillic text correctly."""
    return leads_to_csv(leads).encode("utf-8-sig")
