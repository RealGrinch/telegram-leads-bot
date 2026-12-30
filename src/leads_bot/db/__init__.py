"""SQLite persistence for leads."""

from leads_bot.db.models import Lead
from leads_bot.db.repository import LeadRepository

__all__ = ["Lead", "LeadRepository"]
