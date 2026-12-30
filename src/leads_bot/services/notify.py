"""Admin notifications for newly submitted leads."""

from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from leads_bot.db.models import Lead
from leads_bot.texts import format_lead_card

logger = logging.getLogger(__name__)


async def notify_admins(bot: Bot, admin_ids: list[int] | frozenset[int], lead: Lead) -> None:
    """Send a formatted lead card to every configured admin."""
    if not admin_ids:
        logger.warning("Lead #%s saved, but ADMIN_IDS is empty", lead.id)
        return

    text = format_lead_card(
        lead_id=lead.id,
        name=lead.full_name,
        phone=lead.phone,
        service_id=lead.service,
        comment=lead.comment,
        username=lead.username,
        user_id=lead.user_id,
        created_at=lead.created_at,
        heading="Новая заявка",
    )
    for admin_id in admin_ids:
        try:
            await bot.send_message(admin_id, text)
        except TelegramAPIError:
            logger.exception("Failed to notify admin %s about lead #%s", admin_id, lead.id)
