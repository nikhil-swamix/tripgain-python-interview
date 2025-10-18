from fastapi import FastAPI
import subprocess, json

app = FastAPI()

@app.get("/flight-search")
def flight_search(origin: str, destination: str, journey_date: str):
    # Run your playwright script with arguments or a callable function
    result = subprocess.run(
        ["python", "flight_search_automation.py", origin, destination, journey_date],
        capture_output=True,
        text=True
    )
    # Load scraped data
    with open("flight_results.json") as f:
        data = json.load(f)
    return data
