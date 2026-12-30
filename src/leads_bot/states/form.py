"""Finite-state machine for the lead intake form."""

from aiogram.fsm.state import State, StatesGroup


class LeadForm(StatesGroup):
    name = State()
    phone = State()
    service = State()
    comment = State()
    confirm = State()
    edit_menu = State()
