"""Lead record stored in SQLite."""

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Lead:
    id: int
    user_id: int
    username: str | None
    full_name: str
    phone: str
    service: str
    comment: str | None
    created_at: str
