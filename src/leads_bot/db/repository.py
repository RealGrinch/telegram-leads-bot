"""Async SQLite repository for lead records."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import aiosqlite

from leads_bot.db.models import Lead

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    username TEXT,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    service TEXT NOT NULL,
    comment TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads (created_at);
CREATE INDEX IF NOT EXISTS idx_leads_service ON leads (service);
"""


def _row_to_lead(row: aiosqlite.Row) -> Lead:
    return Lead(
        id=row["id"],
        user_id=row["user_id"],
        username=row["username"],
        full_name=row["full_name"],
        phone=row["phone"],
        service=row["service"],
        comment=row["comment"],
        created_at=row["created_at"],
    )


class LeadRepository:
    """Thin data-access layer around a single SQLite file."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self._conn: aiosqlite.Connection | None = None

    @property
    def connection(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Database is not connected")
        return self._conn

    async def connect(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._conn.executescript(SCHEMA)
        await self._conn.commit()
        logger.info("Connected to SQLite database at %s", self.db_path)

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None
            logger.info("Closed SQLite database")

    async def add_lead(
        self,
        *,
        user_id: int,
        username: str | None,
        full_name: str,
        phone: str,
        service: str,
        comment: str | None,
        created_at: str | None = None,
    ) -> Lead:
        timestamp = created_at or datetime.now(UTC).replace(microsecond=0).isoformat()
        cursor = await self.connection.execute(
            """
            INSERT INTO leads (user_id, username, full_name, phone, service, comment, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, username, full_name, phone, service, comment, timestamp),
        )
        await self.connection.commit()
        lead_id = cursor.lastrowid
        if lead_id is None:
            raise RuntimeError("Failed to insert lead")
        lead = await self.get_lead(lead_id)
        if lead is None:
            raise RuntimeError("Inserted lead was not found")
        return lead

    async def get_lead(self, lead_id: int) -> Lead | None:
        cursor = await self.connection.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
        row = await cursor.fetchone()
        return _row_to_lead(row) if row else None

    async def list_recent(self, limit: int = 10) -> list[Lead]:
        safe_limit = max(1, min(limit, 100))
        cursor = await self.connection.execute(
            "SELECT * FROM leads ORDER BY id DESC LIMIT ?",
            (safe_limit,),
        )
        rows = await cursor.fetchall()
        return [_row_to_lead(row) for row in rows]

    async def list_all(self) -> list[Lead]:
        cursor = await self.connection.execute("SELECT * FROM leads ORDER BY id ASC")
        rows = await cursor.fetchall()
        return [_row_to_lead(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.connection.execute("SELECT COUNT(*) AS total FROM leads")
        row = await cursor.fetchone()
        return int(row["total"]) if row else 0

    async def stats(self) -> dict[str, object]:
        now = datetime.now(UTC)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        week_start = (now - timedelta(days=7)).replace(microsecond=0).isoformat()

        total = await self.count()

        cursor = await self.connection.execute(
            "SELECT COUNT(*) AS total FROM leads WHERE created_at >= ?",
            (today_start,),
        )
        today_row = await cursor.fetchone()
        today = int(today_row["total"]) if today_row else 0

        cursor = await self.connection.execute(
            "SELECT COUNT(*) AS total FROM leads WHERE created_at >= ?",
            (week_start,),
        )
        week_row = await cursor.fetchone()
        last_7_days = int(week_row["total"]) if week_row else 0

        cursor = await self.connection.execute(
            """
            SELECT service, COUNT(*) AS total
            FROM leads
            GROUP BY service
            ORDER BY total DESC, service ASC
            """
        )
        by_service = [(row["service"], int(row["total"])) for row in await cursor.fetchall()]
        return {
            "total": total,
            "today": today,
            "last_7_days": last_7_days,
            "by_service": by_service,
        }
