"""Admin commands: recent leads, CSV export and stats."""

from __future__ import annotations

import logging
from datetime import UTC, datetime

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, Message

from leads_bot.db.repository import LeadRepository
from leads_bot.filters import IsAdmin
from leads_bot.services.export import leads_to_csv_bytes
from leads_bot.texts import ADMIN_ONLY, EMPTY_EXPORT, NO_LEADS, format_lead_card, format_stats

logger = logging.getLogger(__name__)
router = Router(name="admin")

DEFAULT_LEADS_LIMIT = 10
MAX_LEADS_LIMIT = 50


@router.message(Command("leads"), IsAdmin())
async def cmd_leads(message: Message, command: CommandObject, repo: LeadRepository) -> None:
    limit = _parse_limit(command.args)
    leads = await repo.list_recent(limit)
    if not leads:
        await message.answer(NO_LEADS)
        return

    await message.answer(f"Последние заявки: {len(leads)}")
    for lead in leads:
        await message.answer(
            format_lead_card(
                lead_id=lead.id,
                name=lead.full_name,
                phone=lead.phone,
                service_id=lead.service,
                comment=lead.comment,
                username=lead.username,
                user_id=lead.user_id,
                created_at=lead.created_at,
                heading="Заявка",
            )
        )


@router.message(Command("export"), IsAdmin())
async def cmd_export(message: Message, repo: LeadRepository) -> None:
    leads = await repo.list_all()
    if not leads:
        await message.answer(EMPTY_EXPORT)
        return

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    document = BufferedInputFile(leads_to_csv_bytes(leads), filename=f"leads-{stamp}.csv")
    await message.answer_document(document, caption=f"Экспорт заявок: {len(leads)}")
    admin_id = message.from_user.id if message.from_user else "?"
    logger.info("Admin %s exported %s leads", admin_id, len(leads))


@router.message(Command("stats"), IsAdmin())
async def cmd_stats(message: Message, repo: LeadRepository) -> None:
    stats = await repo.stats()
    await message.answer(
        format_stats(
            total=int(stats["total"]),
            today=int(stats["today"]),
            last_7_days=int(stats["last_7_days"]),
            by_service=list(stats["by_service"]),  # type: ignore[arg-type]
        )
    )


@router.message(Command("leads"))
@router.message(Command("export"))
@router.message(Command("stats"))
async def admin_only(message: Message) -> None:
    await message.answer(ADMIN_ONLY)


def _parse_limit(raw: str | None) -> int:
    if not raw:
        return DEFAULT_LEADS_LIMIT
    try:
        value = int(raw.split()[0])
    except ValueError:
        return DEFAULT_LEADS_LIMIT
    return max(1, min(value, MAX_LEADS_LIMIT))
