# telegram-leads-bot

**Демо-проект.** Портфолио-пример Telegram-бота для приёма заявок. Это учебный рабочий каркас, а не готовый продакшен-сервис конкретной компании.

Автор: **Anton Rogachev**

Бот проводит клиента по короткой анкете, проверяет российский номер телефона, сохраняет заявку в SQLite и уведомляет администраторов. Админ может посмотреть последние заявки, выгрузить CSV и открыть статистику.

## Возможности

- Приветствие `/start` и inline-меню
- Многошаговая анкета на FSM: имя, телефон, услуга кнопками, комментарий
- Нормализация телефона к виду `+7XXXXXXXXXX`
- Шаг подтверждения с правкой полей и отменой
- Сохранение заявок в SQLite
- Карточка новой заявки администраторам
- Команды администратора: `/leads`, `/export`, `/stats`
- Конфиг через переменные окружения и `.env`
- Базовая защита от флуда, логирование и обработка ошибок
- Тесты pytest без сетевых вызовов Telegram
- Docker и GitHub Actions

## Сценарий диалога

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

## Быстрый старт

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

## Docker

```bash
cp .env.example .env
# заполните BOT_TOKEN и ADMIN_IDS
docker compose up --build
```

База сохраняется в локальной папке `data/`.

## Команды

Для клиента:

- `/start` — открыть меню и начать заявку

Для администратора из `ADMIN_IDS`:

- `/leads` — последние 10 заявок
- `/leads 20` — последние N заявок, максимум 50
- `/export` — CSV-файл со всеми заявками
- `/stats` — количество заявок и разбивка по услугам

## Структура проекта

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

## Проверки

```bash
ruff check .
ruff format --check .
pytest
```

CI запускает те же команды на Python 3.11 и 3.12.

## English

**Demo project.** This repository is a portfolio sample of a Telegram lead-intake bot. It is a working reference implementation, not a production deployment for a specific business.

Author: **Anton Rogachev**

The bot greets the user, collects a lead through an FSM form, validates and normalizes a Russian phone number, stores the lead in SQLite, and notifies admins. Admins can list recent leads, export CSV, and view stats.

### Features

- `/start` greeting with an inline menu
- Multi-step form: name, phone, service buttons, comment
- Phone normalization to `+7XXXXXXXXXX`
- Confirmation step with edit and cancel
- SQLite storage via `aiosqlite`
- Admin notifications with a formatted lead card
- Admin commands: `/leads`, `/export`, `/stats`
- Settings from environment variables / `.env` through pydantic-settings
- Basic anti-flood middleware, logging, and error handling
- pytest coverage for validators, the DB layer, and CSV export
- Dockerfile, docker-compose, ruff, and GitHub Actions CI

### Setup and run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m leads_bot
```

Set `BOT_TOKEN`, `ADMIN_IDS`, and `DB_PATH` in `.env`. Never commit a real token.

Docker:

```bash
cp .env.example .env
docker compose up --build
```

### Checks

```bash
ruff check .
ruff format --check .
pytest
```

## License

MIT
