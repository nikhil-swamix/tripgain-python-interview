# flight_search_automation.py
"""
Automated flight scraper using Playwright.
Scrapes flight details such as airline, flight number, times, and price.
"""

from playwright.sync_api import sync_playwright
import json
from datetime import datetime


def scrape_flights(origin: str, destination: str, journey_date: str):
    """
    Scrapes flight details from the target website and returns a list of flights.
    """
    flights = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("https://www.budgticket.in", timeout=60000)
            page.wait_for_load_state("networkidle")

            # Fill in the search form (update selectors after inspecting the site)
            page.fill("#origin-input", origin)
            page.fill("#destination-input", destination)
            page.fill("#date-input", journey_date)
            page.click("#search-button")

            # Wait for results to load (adjust selector as needed)
            page.wait_for_selector(".flight-card", timeout=20000)

            # Extract each flight card’s details
            cards = page.query_selector_all(".flight-card")
            for card in cards:
                try:
                    airline = card.query_selector(".airline-name").inner_text()
                    flight_number = card.query_selector(".flight-number").inner_text()
                    departure = card.query_selector(".departure-time").inner_text()
                    arrival = card.query_selector(".arrival-time").inner_text()
                    price = card.query_selector(".price").inner_text()

                    flights.append({
                        "airline": airline,
                        "flight_number": flight_number,
                        "departure": departure,
                        "arrival": arrival,
                        "price": price,
                        "origin": origin,
                        "destination": destination,
                        "search_datetime": datetime.utcnow().isoformat() + "Z"
                    })
                except Exception as e:
                    print(f"Skipping a flight card due to missing data: {e}")

            browser.close()

        # Save to local JSON file
        with open("flight_results.json", "w", encoding="utf-8") as f:
            json.dump(flights, f, indent=2, ensure_ascii=False)

        print(f"✅ Total Flights Extracted: {len(flights)}")

    except Exception as e:
        print(f"❌ Error during scraping: {e}")

    return flights
