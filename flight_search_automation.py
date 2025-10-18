import os
import json
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError

LAST_SEARCH_FILE = "last_search.json"

def scrape_flights(origin=None, destination=None, journey_date=None):
    # Load last search if exists
    if os.path.exists(LAST_SEARCH_FILE):
        with open(LAST_SEARCH_FILE, "r") as f:
            last_search = json.load(f)
        origin = origin or last_search.get("origin", "Bangalore")
        destination = destination or last_search.get("destination", "Delhi")
        journey_date = journey_date or last_search.get("journey_date", "2025-10-20")
    else:
        origin = origin or "Bangalore"
        destination = destination or "Delhi"
        journey_date = journey_date or "2025-10-20"

    flights = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)  # headless for FastAPI
            page = browser.new_page()
            page.goto("https://www.budgetticket.in/", timeout=60000)
            page.wait_for_load_state("networkidle", timeout=60000)

            # Fill Origin
            from_input = page.wait_for_selector('input[placeholder="From"]', timeout=30000)
            from_input.click()
            from_input.fill("")
            for char in origin:
                from_input.type(char, delay=50)
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

            # Fill Destination
            to_input = page.wait_for_selector('input[placeholder="To"]', timeout=30000)
            to_input.click()
            to_input.fill("")
            for char in destination:
                to_input.type(char, delay=50)
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")

            # Fill Journey Date
            date_input = page.wait_for_selector('input[name="depart_date"]', timeout=30000)
            date_input.click()
            date_input.fill(journey_date)
            page.keyboard.press("Enter")

            # Click search
            page.click('button[type="submit"]')
            page.wait_for_selector('div.flight-listing', timeout=60000)

            # Extract flights
            flight_cards = page.query_selector_all('div.flight-listing')
            for card in flight_cards:
                try:
                    airline = card.query_selector('span.airline-name').inner_text().strip()
                    flight_number = card.query_selector('span.flight-number').inner_text().strip()
                    departure = card.query_selector('span.depart-time').inner_text().strip()
                    arrival = card.query_selector('span.arrive-time').inner_text().strip()
                    price = card.query_selector('span.price').inner_text().strip()
                    flights.append({
                        "airline": airline,
                        "flight_number": flight_number,
                        "departure": departure,
                        "arrival": arrival,
                        "price": price,
                        "origin": origin,
                        "destination": destination,
                        "searchdatetime": datetime.utcnow().isoformat() + "Z"
                    })
                except:
                    continue

            browser.close()

            # Save last search
            with open(LAST_SEARCH_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "origin": origin,
                    "destination": destination,
                    "journey_date": journey_date
                }, f, indent=4)

    except TimeoutError:
        print("Error: Page elements not found or timed out.")
    except Exception as e:
        print("Error:", e)

    # Save flights to JSON
    with open("flight_results.json", "w", encoding="utf-8") as f:
        json.dump(flights, f, indent=4, ensure_ascii=False)

    print(f"Total Flights Extracted: {len(flights)}")
    return flights
