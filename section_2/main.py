
import json

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from models import FlightSearchResponse
from scraper import scrape_flight_data

app = FastAPI()

@app.get("/flight-search", response_model=FlightSearchResponse)
def flight_search(
    origin: str = Query(..., description="IATA code of the origin airport"),
    destination: str = Query(..., description="IATA code of the destination airport"),
    journey_date: str = Query(..., description="Date of the journey in YYYY-MM-DD format")
):

    try:
        output = scrape_flight_data(origin, destination, journey_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Optionally save to file
    with open("flight_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4, ensure_ascii=False)

    return JSONResponse(status_code=200, content=output)
