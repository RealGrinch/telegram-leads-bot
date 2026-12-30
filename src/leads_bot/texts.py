"""User-facing copy and service catalog."""

from html import escape

SERVICES: dict[str, str] = {
    "telegram_bot": "Telegram-бот",
    "web_app": "Веб-приложение",
    "automation": "Автоматизация и скрипты",
    "consulting": "Консультация",
    "other": "Другое",
}

GREETING = (
    "Здравствуйте! Это бот приёма заявок.\n\n"
    "Оставьте заявку в несколько шагов: имя, телефон, услуга и комментарий. "
    "После проверки данные получит менеджер."
)

ABOUT = (
    "Как проходит заявка:\n"
    "1. Вы указываете имя и телефон.\n"
    "2. Выбираете услугу кнопкой.\n"
    "3. При желании добавляете комментарий.\n"
    "4. Проверяете карточку и подтверждаете отправку.\n\n"
    "Телефон можно ввести в формате +7, 8 или 10 цифр."
)

ASK_NAME = "Шаг 1 из 4. Как к вам обращаться?"
ASK_PHONE = (
    "Шаг 2 из 4. Укажите номер телефона.\n"
    "Подойдут форматы +7 999 123-45-67, 8 999 123 45 67 или 9991234567."
)
ASK_SERVICE = "Шаг 3 из 4. Выберите услугу:"
ASK_COMMENT = "Шаг 4 из 4. Комментарий к заявке. Можно пропустить этот шаг."

INVALID_NAME = "Укажите имя длиной от 2 до 80 символов. Можно использовать буквы, пробел и дефис."
INVALID_PHONE = (
    "Не получилось распознать номер. Введите российский номер, например +7 999 123-45-67."
)
INVALID_COMMENT = "Комментарий слишком длинный. Сократите его до 1000 символов."
NEED_SERVICE_BUTTON = "Выберите услугу кнопкой из списка."
FORM_CANCELLED = "Заявка отменена. Можно начать заново из меню."
FORM_SAVED = "Заявка принята. Мы свяжемся с вами по указанному телефону."
THROTTLE_NOTICE = "Слишком много сообщений подряд. Подождите секунду."
GENERIC_ERROR = "Произошла ошибка. Попробуйте ещё раз чуть позже."
ADMIN_ONLY = "Эта команда доступна только администратору."
NO_LEADS = "Заявок пока нет."
EMPTY_EXPORT = "Экспортировать нечего: заявок пока нет."


def service_title(service_id: str) -> str:
    return SERVICES.get(service_id, service_id)


def format_lead_card(
    *,
    lead_id: int | None,
    name: str,
    phone: str,
    service_id: str,
    comment: str | None,
    username: str | None = None,
    user_id: int | None = None,
    created_at: str | None = None,
    heading: str = "Заявка",
) -> str:
    """Build an HTML lead card for confirmation and admin notifications."""
    lines = [f"<b>{escape(heading)}</b>"]
    if lead_id is not None:
        lines[0] = f"<b>{escape(heading)} #{lead_id}</b>"
    lines.extend(
        [
            f"Имя: {escape(name)}",
            f"Телефон: {escape(phone)}",
            f"Услуга: {escape(service_title(service_id))}",
            f"Комментарий: {escape(comment) if comment else '—'}",
        ]
    )
    if username or user_id is not None:
        user_label = f"@{escape(username)}" if username else "без username"
        if user_id is not None:
            user_label = f"{user_label} (id {user_id})"
        lines.append(f"Пользователь: {user_label}")
    if created_at:
        lines.append(f"Время: {escape(created_at)}")
    return "\n".join(lines)


def format_stats(
    *,
    total: int,
    today: int,
    last_7_days: int,
    by_service: list[tuple[str, int]],
) -> str:
    lines = [
        "<b>Статистика заявок</b>",
        f"Всего: {total}",
        f"Сегодня: {today}",
        f"За 7 дней: {last_7_days}",
        "",
        "По услугам:",
    ]
    if not by_service:
        lines.append("—")
    else:
        for service_id, count in by_service:
            lines.append(f"• {escape(service_title(service_id))}: {count}")
    return "\n".join(lines)
