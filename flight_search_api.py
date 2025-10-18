from fastapi import FastAPI, Query
from flight_search_automation import scrape_flights

app = FastAPI(title="BudgetTicket Flight Search API")

@app.get("/flight-search")
def flight_search(
    origin: str = Query(None),
    destination: str = Query(None),
    journey_date: str = Query(None)
):
    """
    Call the scraper with optional query parameters.
    Uses last search if any parameter is missing.
    """
    flights = scrape_flights(origin, destination, journey_date)
    return flights
