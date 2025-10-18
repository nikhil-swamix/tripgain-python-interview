from playwright.sync_api import sync_playwright
import json, datetime

def scrape_flights(origin, destination, date):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.budgticket.in")
        # Automate filling form, clicking search, and scraping flight details...
        # For each flight, collect airline, number, departure/arrival time, price
        # Store as list of dictionaries, save as flight_results.json
        flights = []
        # [Your scraping logic here]
        page.close()
        browser.close()
    output = {
        "search_datetime": datetime.datetime.utcnow().isoformat(),
        "origin": origin,
        "destination": destination,
        "results": flights
    }
    with open("flight_results.json", "w") as f:
        json.dump(output, f)
    print(f"Total flights extracted: {len(flights)}")

# scrape_flights("Bangalore", "Delhi", "2025-11-01")