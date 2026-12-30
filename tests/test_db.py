"""SQLite repository tests."""

from datetime import UTC, datetime, timedelta

from leads_bot.db.repository import LeadRepository


async def test_add_and_get_lead(repo: LeadRepository) -> None:
    lead = await repo.add_lead(
        user_id=42,
        username="ivan",
        full_name="Иван Петров",
        phone="+79991234567",
        service="telegram_bot",
        comment="Нужен бот для заявок",
    )

    stored = await repo.get_lead(lead.id)
    assert stored is not None
    assert stored.full_name == "Иван Петров"
    assert stored.phone == "+79991234567"
    assert stored.service == "telegram_bot"
    assert stored.username == "ivan"
    assert stored.comment == "Нужен бот для заявок"
    assert await repo.count() == 1


async def test_list_recent_returns_newest_first(repo: LeadRepository) -> None:
    first = await repo.add_lead(
        user_id=1,
        username=None,
        full_name="Первый",
        phone="+79990000001",
        service="consulting",
        comment=None,
    )
    second = await repo.add_lead(
        user_id=2,
        username="second",
        full_name="Второй",
        phone="+79990000002",
        service="web_app",
        comment="Сайт",
    )

    recent = await repo.list_recent(1)
    assert [lead.id for lead in recent] == [second.id]
    all_recent = await repo.list_recent(10)
    assert [lead.id for lead in all_recent] == [second.id, first.id]


async def test_stats_counts_today_week_and_services(repo: LeadRepository) -> None:
    now = datetime.now(UTC).replace(microsecond=0)
    old = (now - timedelta(days=10)).isoformat()
    recent = (now - timedelta(days=2)).isoformat()
    today = now.isoformat()

    await repo.add_lead(
        user_id=1,
        username=None,
        full_name="Старый",
        phone="+79990000001",
        service="other",
        comment=None,
        created_at=old,
    )
    await repo.add_lead(
        user_id=2,
        username=None,
        full_name="Неделя",
        phone="+79990000002",
        service="telegram_bot",
        comment=None,
        created_at=recent,
    )
    await repo.add_lead(
        user_id=3,
        username=None,
        full_name="Сегодня",
        phone="+79990000003",
        service="telegram_bot",
        comment=None,
        created_at=today,
    )

    stats = await repo.stats()
    assert stats["total"] == 3
    assert stats["today"] == 1
    assert stats["last_7_days"] == 2
    assert stats["by_service"][0] == ("telegram_bot", 2)


async def test_data_survives_reconnect(tmp_path) -> None:
    db_path = tmp_path / "persist.db"
    first = LeadRepository(db_path)
    await first.connect()
    lead = await first.add_lead(
        user_id=7,
        username="persist",
        full_name="Мария",
        phone="+79991112233",
        service="automation",
        comment=None,
    )
    await first.close()

    second = LeadRepository(db_path)
    await second.connect()
    stored = await second.get_lead(lead.id)
    await second.close()

    assert stored is not None
    assert stored.full_name == "Мария"
    assert stored.phone == "+79991112233"
