"""Utility launcher for the BudgetTicket automation demo."""

from __future__ import annotations

import asyncio
from datetime import date, timedelta

try:
    from .flight_search_automation import FlightSearchParams, run_flight_search
except ImportError:  # pragma: no cover - fallback for direct execution
    from flight_search_automation import FlightSearchParams, run_flight_search

DEFAULT_ORIGIN = "Bangalore"
DEFAULT_DESTINATION = "Delhi"
DEFAULT_LEAD_DAYS = 20


async def run_default_search() -> None:
    """Trigger the scraper with default Bangalore → Delhi inputs."""
    params = FlightSearchParams.create(
        DEFAULT_ORIGIN,
        DEFAULT_DESTINATION,
        (date.today() + timedelta(days=DEFAULT_LEAD_DAYS)).isoformat(),
    )
    await run_flight_search(params, headless=True, persist=True, log_summary=True)


if __name__ == "__main__":
    asyncio.run(run_default_search())
