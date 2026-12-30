"""Inline keyboards for the public lead form."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from leads_bot.texts import SERVICES


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Оставить заявку", callback_data="menu:apply")
    builder.button(text="Как это работает", callback_data="menu:about")
    builder.adjust(1)
    return builder.as_markup()


def about_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Оставить заявку", callback_data="menu:apply")
    builder.button(text="В меню", callback_data="menu:home")
    builder.adjust(1)
    return builder.as_markup()


def cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Отменить", callback_data="form:cancel")]]
    )


def comment_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Пропустить", callback_data="form:skip_comment")
    builder.button(text="Отменить", callback_data="form:cancel")
    builder.adjust(2)
    return builder.as_markup()


def service_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for service_id, title in SERVICES.items():
        builder.button(text=title, callback_data=f"service:{service_id}")
    builder.button(text="Отменить", callback_data="form:cancel")
    builder.adjust(1)
    return builder.as_markup()


def confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Подтвердить", callback_data="form:confirm")
    builder.button(text="Изменить", callback_data="form:edit")
    builder.button(text="Отменить", callback_data="form:cancel")
    builder.adjust(1)
    return builder.as_markup()


def edit_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Имя", callback_data="form:edit:name")
    builder.button(text="Телефон", callback_data="form:edit:phone")
    builder.button(text="Услуга", callback_data="form:edit:service")
    builder.button(text="Комментарий", callback_data="form:edit:comment")
    builder.button(text="Назад к проверке", callback_data="form:back_confirm")
    builder.adjust(2, 2, 1)
    return builder.as_markup()
