# telegram-leads-bot

**Demo project.** This repository is a portfolio sample of a Telegram lead-intake bot. It is a working reference implementation, not a production deployment for a specific business.

Author: **Anton Rogachev**, Python developer, available for freelance. Contact: [antoxa.rogachev@gmail.com](mailto:antoxa.rogachev@gmail.com) or Telegram [https://t.me/The_RealGrinch](https://t.me/The_RealGrinch)

The bot greets the user, walks them through a short form, validates and normalizes a Russian phone number, stores the lead in SQLite, and notifies admins. Admins can list recent leads, export CSV, and view stats.

## Features

- `/start` greeting with an inline menu
- Multi-step FSM form: name, phone, service buttons, comment
- Phone normalization to `+7XXXXXXXXXX`
- Confirmation step with field editing and cancel
- SQLite storage via `aiosqlite`
- Admin notifications with a formatted lead card
- Admin commands: `/leads`, `/export`, `/stats`
- Settings from environment variables / `.env` through pydantic-settings
- Basic anti-flood middleware, logging, and error handling
- pytest coverage without Telegram network calls (validators, the DB layer, and CSV export)
- Dockerfile, docker-compose, ruff, and GitHub Actions CI

## Dialog flow

```mermaid
flowchart TD
    startCmd["/start"] --> menu[Greeting and menu]
    menu --> about[How it works]
    menu --> name[Name]
    about --> menu
    name --> phone[Phone]
    phone --> service[Service buttons]
    service --> comment[Comment or skip]
    comment --> confirm[Review the lead]
    confirm --> edit[Edit a field]
    edit --> confirm
    confirm --> cancel[Cancel]
    cancel --> menu
    confirm --> save[Save to SQLite]
    save --> notify[Notify admins]
```

The client can cancel the form at any step. After a field is edited, the bot shows the confirmation card again.

## Quick start

You need Python 3.11+ and a bot token from [@BotFather](https://t.me/BotFather).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Fill in `.env`:

```env
BOT_TOKEN=token_from_BotFather
ADMIN_IDS=your_telegram_id
DB_PATH=data/leads.db
```

You can get your numeric Telegram ID from bots such as `@userinfobot`. List several admins separated by commas.

Run:

```bash
python -m leads_bot
```

or:

```bash
leads-bot
```

Keep a real token only in `.env`. The `.env` file is not committed to git.

## Docker

```bash
cp .env.example .env
# fill in BOT_TOKEN and ADMIN_IDS
docker compose up --build
```

The database is stored in the local `data/` folder.

## Commands

For the client:

- `/start` — open the menu and start a lead

For an admin listed in `ADMIN_IDS`:

- `/leads` — last 10 leads
- `/leads 20` — last N leads, maximum 50
- `/export` — CSV file with all leads
- `/stats` — lead count and breakdown by service

## Project structure

```text
src/leads_bot/
  __main__.py          # entry point
  bot.py               # Bot and Dispatcher
  config.py            # pydantic-settings
  texts.py             # copy and service catalog
  filters.py           # admin filter
  db/                  # models and SQLite repository
  services/            # validation, CSV, notifications
  states/              # form FSM
  keyboards/           # inline keyboards
  routers/             # user and admin handlers
  middlewares/         # anti-flood and errors
tests/                 # validators, DB, CSV, config, startup
```

## Checks

```bash
ruff check .
ruff format --check .
pytest
```

CI runs the same commands on Python 3.11 and 3.12.

---

## Русский

**Демо-проект.** Портфолио-пример Telegram-бота для приёма заявок. Это учебный рабочий каркас, а не готовый продакшен-сервис конкретной компании.

Автор: **Anton Rogachev**, Python-разработчик, доступен для фриланса. Контакт: [antoxa.rogachev@gmail.com](mailto:antoxa.rogachev@gmail.com) или Telegram [https://t.me/The_RealGrinch](https://t.me/The_RealGrinch)

Бот проводит клиента по короткой анкете, проверяет российский номер телефона, сохраняет заявку в SQLite и уведомляет администраторов. Админ может посмотреть последние заявки, выгрузить CSV и открыть статистику.

### Возможности

- Приветствие `/start` и inline-меню
- Многошаговая анкета на FSM: имя, телефон, услуга кнопками, комментарий
- Нормализация телефона к виду `+7XXXXXXXXXX`
- Шаг подтверждения с правкой полей и отменой
- Сохранение заявок в SQLite через `aiosqlite`
- Карточка новой заявки администраторам
- Команды администратора: `/leads`, `/export`, `/stats`
- Конфиг через переменные окружения и `.env` (pydantic-settings)
- Базовая защита от флуда, логирование и обработка ошибок
- Тесты pytest без сетевых вызовов Telegram: валидаторы, слой БД и CSV-экспорт
- Dockerfile, docker-compose, ruff и GitHub Actions CI

### Сценарий диалога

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

### Быстрый старт

Нужны Python 3.11+ и токен бота от [@BotFather](https://t.me/BotFather).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Заполните `.env`:

```env
BOT_TOKEN=токен_от_BotFather
ADMIN_IDS=ваш_telegram_id
DB_PATH=data/leads.db
```

Свой числовой Telegram ID можно узнать у ботов вроде `@userinfobot`. Несколько администраторов указываются через запятую.

Запуск:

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

### Команды

Для клиента:

- `/start` — открыть меню и начать заявку

Для администратора из `ADMIN_IDS`:

- `/leads` — последние 10 заявок
- `/leads 20` — последние N заявок, максимум 50
- `/export` — CSV-файл со всеми заявками
- `/stats` — количество заявок и разбивка по услугам

### Структура проекта

```text
src/leads_bot/
  __main__.py          # точка входа
  bot.py               # Bot и Dispatcher
  config.py            # pydantic-settings
  texts.py             # тексты и каталог услуг
  filters.py           # фильтр администратора
  db/                  # модели и SQLite-репозиторий
  services/            # валидация, CSV, уведомления
  states/              # FSM анкеты
  keyboards/           # inline-клавиатуры
  routers/             # пользовательские и админ-хендлеры
  middlewares/         # антифлуд и ошибки
tests/                 # валидаторы, БД, CSV, конфиг, startup
```

### Проверки

```bash
ruff check .
ruff format --check .
pytest
```

CI запускает те же команды на Python 3.11 и 3.12.

## License

MIT
