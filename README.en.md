# Telegram bot for lead intake

[Русский](README.md) · **English**

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![CI](https://github.com/RealGrinch/telegram-leads-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/RealGrinch/telegram-leads-bot/actions/workflows/ci.yml)

A client leaves a request in Telegram: name, phone, service, and a comment. The manager gets a lead card right away, can open recent leads and stats, and can export CSV.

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

Demo project with sample data. I can adapt it to your workflow.

## Features

- `/start` greeting and an inline menu: leave a request, or read how it works
- FSM form: name, phone, service buttons, optional comment
- Name check (2–80 characters: letters, spaces, hyphens) and comment check (up to 1000 characters)
- Russian phone numbers normalized to `+7XXXXXXXXXX` from `+7`, `8`, `7`, and 10-digit input
- Confirmation step with field editing and cancel
- SQLite storage via `aiosqlite`
- New-lead card sent to admins listed in `ADMIN_IDS`
- Admin commands: `/leads`, `/export`, `/stats`
- CSV with a BOM so Excel opens Cyrillic text correctly
- Settings from environment variables and `.env` (pydantic-settings)
- Anti-flood, logging, and error handling
- pytest without Telegram network calls, ruff, Dockerfile, docker-compose, and GitHub Actions CI

Demo service catalog: Telegram bot, web app, automation and scripts, consulting, other.

## Quick start

You need Python 3.11+ and a bot token from [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/RealGrinch/telegram-leads-bot.git
cd telegram-leads-bot
python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate
```

```bat
REM Windows
.venv\Scripts\activate
```

Install dependencies and run:

```bash
pip install .
cp .env.example .env
```

On Windows, copy `.env.example` to `.env` with `copy .env.example .env`.

Fill in `.env`:

```env
BOT_TOKEN=token_from_BotFather
ADMIN_IDS=your_telegram_id
DB_PATH=data/leads.db
```

You can get your numeric Telegram ID from bots such as `@userinfobot`. List several admins separated by commas.

```bash
python -m leads_bot
```

or:

```bash
leads-bot
```

Keep a real token only in `.env`. The `.env` file is not committed to git.

### Docker

```bash
cp .env.example .env
# fill in BOT_TOKEN and ADMIN_IDS
docker compose up --build
```

The database is stored in the local `data/` folder.

### Development and tests

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

CI runs the same commands on Python 3.11 and 3.12.

## Usage example

Client:

1. Sends `/start` and taps the button to leave a request.
2. Enters a name and phone, picks a service, and optionally adds a comment.
3. Reviews the card, edits a field if needed, and confirms.

Admin listed in `ADMIN_IDS`:

- `/leads` — last 10 leads
- `/leads 20` — last N leads, maximum 50
- `/export` — CSV file with all leads
- `/stats` — total leads, today, last 7 days, and a breakdown by service

## Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `BOT_TOKEN` | Bot token from BotFather | required |
| `ADMIN_IDS` | Admin IDs, comma-separated | empty |
| `DB_PATH` | SQLite file path | `data/leads.db` |
| `LOG_LEVEL` | Log level: `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |
| `THROTTLE_RATE` | Minimum interval between a user's messages, in seconds | `0.6` |

## Contacts

**Anton Rogachev (Grinch)** · Hire me: [Telegram @The_RealGrinch](https://t.me/The_RealGrinch) · [Email](mailto:antoxa.rogachev@gmail.com)
