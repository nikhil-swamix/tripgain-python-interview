# flight_search_api.py
"""
FastAPI server exposing the flight scraping function as an API endpoint.
Includes error handling with traceback logging.
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from flight_search_automation import scrape_flights
import traceback


app = FastAPI(
    title="Flight Search API",
    description="Search and scrape live flight data using Playwright automation.",
    version="1.0.0",
)

# Enable CORS (for frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Replace '*' with frontend domain if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/flights/")
def get_flights(
    origin: str = Query(..., example="Bangalore", description="Departure city name"),
    destination: str = Query(..., example="Delhi", description="Arrival city name"),
    journey_date: str = Query(..., example="2025-11-01", description="Journey date in YYYY-MM-DD format"),
):
    """
    Endpoint to fetch flight data based on origin, destination, and date.
    Returns flight results or a detailed error message if something goes wrong.
    """
    try:
        flights = scrape_flights(origin, destination, journey_date)
        return {
            "status": "success",
            "count": len(flights),
            "flights": flights
        }

    except Exception as e:
        print("❌ ERROR:", e)
        traceback.print_exc()  # Prints full traceback to the terminal for debugging
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while scraping flights: {str(e)}"
        )
