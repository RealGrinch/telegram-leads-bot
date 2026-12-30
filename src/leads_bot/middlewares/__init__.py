"""Bot middlewares."""

from leads_bot.middlewares.antiflood import ThrottlingMiddleware
from leads_bot.middlewares.errors import ErrorMiddleware

__all__ = ["ErrorMiddleware", "ThrottlingMiddleware"]
