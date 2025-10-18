from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import asyncio
from flight_search_automation import scrape_flights

app = FastAPI(title="Flight Search API")

@app.get("/flight-search")
async def flight_search(
    origin: str = Query(..., description="Origin city"),
    destination: str = Query(..., description="Destination city"),
    journey_date: str = Query(..., description="Journey date in YYYY-MM-DD")
):
    flights = await scrape_flights(origin, destination, journey_date)
    return JSONResponse(content=flights)
