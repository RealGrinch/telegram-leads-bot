"""Public handlers: greeting, menu and the multi-step lead form."""

from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from leads_bot.config import Settings
from leads_bot.db.repository import LeadRepository
from leads_bot.keyboards.user import (
    about_keyboard,
    cancel_keyboard,
    comment_keyboard,
    confirm_keyboard,
    edit_keyboard,
    main_menu_keyboard,
    service_keyboard,
)
from leads_bot.services.notify import notify_admins
from leads_bot.services.validators import normalize_comment, normalize_name, normalize_phone
from leads_bot.states.form import LeadForm
from leads_bot.texts import (
    ABOUT,
    ASK_COMMENT,
    ASK_NAME,
    ASK_PHONE,
    ASK_SERVICE,
    FORM_CANCELLED,
    FORM_SAVED,
    GREETING,
    INVALID_COMMENT,
    INVALID_NAME,
    INVALID_PHONE,
    NEED_SERVICE_BUTTON,
    SERVICES,
    format_lead_card,
)

logger = logging.getLogger(__name__)
router = Router(name="user")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(GREETING, reply_markup=main_menu_keyboard())


@router.callback_query(F.data == "menu:home")
async def show_home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(GREETING, reply_markup=main_menu_keyboard())


@router.callback_query(F.data == "menu:about")
async def show_about(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(ABOUT, reply_markup=about_keyboard())


@router.callback_query(F.data == "menu:apply")
async def start_form(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(LeadForm.name)
    await state.update_data(editing=False)
    await callback.answer()
    if callback.message:
        await callback.message.answer(ASK_NAME, reply_markup=cancel_keyboard())


@router.callback_query(F.data == "form:cancel")
async def cancel_form(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.answer(FORM_CANCELLED, reply_markup=main_menu_keyboard())


@router.message(LeadForm.name, F.text)
async def process_name(message: Message, state: FSMContext) -> None:
    name = normalize_name(message.text or "")
    if name is None:
        await message.answer(INVALID_NAME, reply_markup=cancel_keyboard())
        return

    await state.update_data(name=name)
    if await _is_editing(state):
        await _show_confirmation_message(message, state)
        return

    await state.set_state(LeadForm.phone)
    await message.answer(ASK_PHONE, reply_markup=cancel_keyboard())


@router.message(LeadForm.phone, F.text)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = normalize_phone(message.text or "")
    if phone is None:
        await message.answer(INVALID_PHONE, reply_markup=cancel_keyboard())
        return

    await state.update_data(phone=phone)
    if await _is_editing(state):
        await _show_confirmation_message(message, state)
        return

    await state.set_state(LeadForm.service)
    await message.answer(ASK_SERVICE, reply_markup=service_keyboard())


@router.message(LeadForm.service)
async def process_service_text(message: Message) -> None:
    await message.answer(NEED_SERVICE_BUTTON, reply_markup=service_keyboard())


@router.callback_query(LeadForm.service, F.data.startswith("service:"))
async def process_service(callback: CallbackQuery, state: FSMContext) -> None:
    service_id = (callback.data or "").split(":", 1)[1]
    if service_id not in SERVICES:
        await callback.answer("Неизвестная услуга", show_alert=True)
        return

    await state.update_data(service=service_id)
    await callback.answer()
    if await _is_editing(state):
        await _show_confirmation_callback(callback, state)
        return

    await state.set_state(LeadForm.comment)
    if callback.message:
        await callback.message.answer(ASK_COMMENT, reply_markup=comment_keyboard())


@router.callback_query(LeadForm.comment, F.data == "form:skip_comment")
async def skip_comment(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(comment=None)
    await callback.answer()
    await _show_confirmation_callback(callback, state)


@router.message(LeadForm.comment, F.text)
async def process_comment(message: Message, state: FSMContext) -> None:
    try:
        comment = normalize_comment(message.text)
    except ValueError:
        await message.answer(INVALID_COMMENT, reply_markup=comment_keyboard())
        return

    await state.update_data(comment=comment)
    await _show_confirmation_message(message, state)


@router.callback_query(LeadForm.confirm, F.data == "form:edit")
async def open_edit_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(LeadForm.edit_menu)
    await callback.answer()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=edit_keyboard())


@router.callback_query(LeadForm.edit_menu, F.data == "form:back_confirm")
async def back_to_confirm(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await _show_confirmation_callback(callback, state)


@router.callback_query(LeadForm.edit_menu, F.data == "form:edit:name")
async def edit_name(callback: CallbackQuery, state: FSMContext) -> None:
    await _begin_edit(callback, state, LeadForm.name, ASK_NAME, cancel_keyboard())


@router.callback_query(LeadForm.edit_menu, F.data == "form:edit:phone")
async def edit_phone(callback: CallbackQuery, state: FSMContext) -> None:
    await _begin_edit(callback, state, LeadForm.phone, ASK_PHONE, cancel_keyboard())


@router.callback_query(LeadForm.edit_menu, F.data == "form:edit:service")
async def edit_service(callback: CallbackQuery, state: FSMContext) -> None:
    await _begin_edit(callback, state, LeadForm.service, ASK_SERVICE, service_keyboard())


@router.callback_query(LeadForm.edit_menu, F.data == "form:edit:comment")
async def edit_comment(callback: CallbackQuery, state: FSMContext) -> None:
    await _begin_edit(callback, state, LeadForm.comment, ASK_COMMENT, comment_keyboard())


@router.callback_query(LeadForm.confirm, F.data == "form:confirm")
async def confirm_lead(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    repo: LeadRepository,
    settings: Settings,
) -> None:
    data = await state.get_data()
    name = data.get("name")
    phone = data.get("phone")
    service = data.get("service")
    comment = data.get("comment")
    if not name or not phone or not service:
        await callback.answer("Заявка заполнена не полностью", show_alert=True)
        await state.clear()
        return

    user = callback.from_user
    lead = await repo.add_lead(
        user_id=user.id,
        username=user.username,
        full_name=name,
        phone=phone,
        service=service,
        comment=comment,
    )
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(FORM_SAVED, reply_markup=main_menu_keyboard())

    logger.info("Saved lead #%s from user %s", lead.id, user.id)
    await notify_admins(bot, settings.admin_ids, lead)


@router.message(LeadForm.name)
@router.message(LeadForm.phone)
@router.message(LeadForm.comment)
@router.message(LeadForm.confirm)
@router.message(LeadForm.edit_menu)
async def unexpected_form_input(message: Message, state: FSMContext) -> None:
    current = await state.get_state()
    if current == LeadForm.confirm.state:
        await message.answer("Подтвердите заявку кнопками ниже.", reply_markup=confirm_keyboard())
        return
    if current == LeadForm.edit_menu.state:
        await message.answer("Выберите поле для изменения.", reply_markup=edit_keyboard())
        return
    await message.answer(
        "Пожалуйста, отправьте текстовое сообщение.",
        reply_markup=cancel_keyboard(),
    )


async def _is_editing(state: FSMContext) -> bool:
    data = await state.get_data()
    return bool(data.get("editing"))


async def _begin_edit(
    callback: CallbackQuery,
    state: FSMContext,
    next_state: State,
    prompt: str,
    keyboard: InlineKeyboardMarkup,
) -> None:
    await state.set_state(next_state)
    await state.update_data(editing=True)
    await callback.answer()
    if callback.message:
        await callback.message.answer(prompt, reply_markup=keyboard)


async def _show_confirmation_message(message: Message, state: FSMContext) -> None:
    await state.update_data(editing=False)
    await state.set_state(LeadForm.confirm)
    await message.answer(await _confirmation_text(state), reply_markup=confirm_keyboard())


async def _show_confirmation_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(editing=False)
    await state.set_state(LeadForm.confirm)
    if callback.message:
        await callback.message.answer(
            await _confirmation_text(state),
            reply_markup=confirm_keyboard(),
        )


async def _confirmation_text(state: FSMContext) -> str:
    data = await state.get_data()
    return format_lead_card(
        lead_id=None,
        name=str(data.get("name", "")),
        phone=str(data.get("phone", "")),
        service_id=str(data.get("service", "")),
        comment=data.get("comment"),
        heading="Проверьте заявку",
    )
