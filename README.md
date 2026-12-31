# Telegram-бот для приёма заявок

**Русский** · [English](README.en.md)

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![CI](https://github.com/RealGrinch/telegram-leads-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/RealGrinch/telegram-leads-bot/actions/workflows/ci.yml)

Клиент оставляет заявку в Telegram: имя, телефон, услуга и комментарий. Менеджер сразу получает карточку, может открыть последние заявки, статистику и выгрузить CSV.

```mermaid
flowchart TD
    startCmd["/start"] --> menu[Приветствие и меню]
    menu --> about[Как это работает]
    menu --> name[Имя]
    about --> menu
    name --> phone[Телефон]
    phone --> service[Услуга кнопками]
    service --> comment[Комментарий или пропуск]
    comment --> confirm[Проверка заявки]
    confirm --> edit[Изменить поле]
    edit --> confirm
    confirm --> cancel[Отмена]
    cancel --> menu
    confirm --> save[Сохранить в SQLite]
    save --> notify[Уведомить администраторов]
```

Клиент может отменить анкету на любом шаге. После правки поля бот снова показывает карточку подтверждения.

Демонстрационный проект на тестовых данных. Адаптирую под ваши задачи.

## Возможности

- Приветствие `/start` и inline-меню: «Оставить заявку» и «Как это работает»
- Анкета на FSM: имя, телефон, услуга кнопками, необязательный комментарий
- Проверка имени (2–80 символов: буквы, пробел, дефис) и комментария (до 1000 символов)
- Нормализация российского номера к виду `+7XXXXXXXXXX` из форматов `+7`, `8`, `7` и 10 цифр
- Шаг подтверждения с правкой полей и отменой
- Сохранение заявок в SQLite через `aiosqlite`
- Карточка новой заявки администраторам из `ADMIN_IDS`
- Команды администратора: `/leads`, `/export`, `/stats`
- CSV с BOM, чтобы Excel корректно открывал кириллицу
- Конфиг через переменные окружения и `.env` (pydantic-settings)
- Антифлуд, логирование и обработка ошибок
- Тесты pytest без сетевых вызовов Telegram, ruff, Dockerfile, docker-compose и GitHub Actions CI

Каталог услуг в демо: Telegram-бот, веб-приложение, автоматизация и скрипты, консультация, другое.

## Быстрый старт

Нужны Python 3.11+ и токен бота от [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/RealGrinch/telegram-leads-bot.git
cd telegram-leads-bot
python -m venv .venv
```

Активация окружения:

```bash
# Linux / macOS
source .venv/bin/activate
```

```bat
REM Windows
.venv\Scripts\activate
```

Установка зависимостей и запуск:

```bash
pip install .
cp .env.example .env
```

На Windows скопируйте `.env.example` в `.env` командой `copy .env.example .env`.

Заполните `.env`:

```env
BOT_TOKEN=токен_от_BotFather
ADMIN_IDS=ваш_telegram_id
DB_PATH=data/leads.db
```

Числовой Telegram ID можно узнать у ботов вроде `@userinfobot`. Несколько администраторов указываются через запятую.

```bash
python -m leads_bot
```

или:

```bash
leads-bot
```

Реальный токен храните только в `.env`. Файл `.env` в git не попадает.

### Docker

```bash
cp .env.example .env
# заполните BOT_TOKEN и ADMIN_IDS
docker compose up --build
```

База сохраняется в локальной папке `data/`.

### Разработка и тесты

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

CI запускает те же команды на Python 3.11 и 3.12.

## Пример использования

Клиент:

1. Отправляет `/start` и нажимает «Оставить заявку».
2. Вводит имя и телефон, выбирает услугу кнопкой, при желании пишет комментарий.
3. Проверяет карточку, при необходимости правит поле и подтверждает отправку.

Администратор из `ADMIN_IDS`:

- `/leads` — последние 10 заявок
- `/leads 20` — последние N заявок, максимум 50
- `/export` — CSV-файл со всеми заявками
- `/stats` — всего заявок, за сегодня, за 7 дней и разбивка по услугам

## Конфигурация

| Переменная | Назначение | По умолчанию |
| --- | --- | --- |
| `BOT_TOKEN` | Токен бота от BotFather | обязательна |
| `ADMIN_IDS` | ID администраторов через запятую | пусто |
| `DB_PATH` | Путь к файлу SQLite | `data/leads.db` |
| `LOG_LEVEL` | Уровень логов: `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |
| `THROTTLE_RATE` | Минимальный интервал между сообщениями пользователя, секунды | `0.6` |

## Контакты

**Антон Рогачев (Grinch)** · Заказать: [Telegram @The_RealGrinch](https://t.me/The_RealGrinch) · [Почта](mailto:antoxa.rogachev@gmail.com)
