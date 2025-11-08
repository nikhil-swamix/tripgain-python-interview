"""FastAPI wrapper around the BudgetTicket Playwright scraper."""

from __future__ import annotations

from datetime import date

from fastapi import FastAPI, HTTPException, Query

try:
    from .flight_search_automation import FlightSearchError, FlightSearchParams, run_flight_search
except ImportError:  # pragma: no cover - fallback for direct execution
    from flight_search_automation import FlightSearchError, FlightSearchParams, run_flight_search

app = FastAPI(
    title="BudgetTicket Flight Search Automation",
    version="1.0.0",
    description="Runs the Playwright scraper on-demand and echoes the scraped data.",
)


@app.get("/flight-search")
async def flight_search(
    origin: str = Query(..., min_length=3, description="Origin city (e.g., Bangalore)."),
    destination: str = Query(..., min_length=3, description="Destination city (e.g., Delhi)."),
    journey_date: date = Query(..., description="Travel date in YYYY-MM-DD format."),
) -> list[dict]:
    try:
        params = FlightSearchParams.create(
            origin=origin,
            destination=destination,
            journey_date=journey_date,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        return await run_flight_search(
            params,
            headless=True,
            persist=True,
            log_summary=False,
        )
    except FlightSearchError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
