

import uvicorn
from fastapi import FastAPI

# --- IMPORTANT ---
# This imports the scrape_flights function from your other file
try:
    from flight_search_automation import scrape_flights
except ImportError:
    print("Error: 'flight_search_automation.py' not found.")
    print("Please make sure both .py files are in the same folder.")
    exit()

# --- Part 2: The FastAPI Application (Q5) ---

app = FastAPI()

@app.get("/flight-search")
async def get_flight_search(origin: str, destination: str, journey_date: str):
    """
    API Endpoint to run the scraper.
    Example: /flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-08
    """
    print(f"API call received: {origin} to {destination}")
    # Note: journey_date is passed but not used by the scraper, per user request
    results = await scrape_flights(origin, destination, journey_date)
    return results

# --- Main execution ---
if __name__ == "__main__":
    print("\n--- Starting FastAPI Server (Q5) ---")
    print("Test by running this in a new terminal:")
    print(f"curl 'http://127.0.0.1:8000/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-08'")
    print("\nStarting server on http://127.0.0.1:8000 (Press CTRL+C to stop)")
    uvicorn.run(app, host="127.0.0.1", port=8000)