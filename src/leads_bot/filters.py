"""Reusable aiogram filters."""

from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message, TelegramObject

from leads_bot.config import Settings


class IsAdmin(BaseFilter):
    """Allow the handler only for configured admin user IDs."""

    async def __call__(self, event: TelegramObject, settings: Settings) -> bool:
        user = None
        if isinstance(event, Message | CallbackQuery):
            user = event.from_user
        if user is None:
            return False
        return user.id in settings.admin_id_set
