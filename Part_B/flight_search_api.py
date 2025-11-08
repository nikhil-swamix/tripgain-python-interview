from fastapi import FastAPI
from flight_search_automation import scrape_flights

app = FastAPI()

@app.get("/flight-search")
def flight_search(origin: str, destination: str, journey_date: str):
    results = scrape_flights(origin=origin, destination=destination, journey_date=journey_date, headless=False)
    return {
        "total_flights": len(results),
        "results": results
    }
