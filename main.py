from fastapi import FastAPI, Query
from playwright.sync_api import sync_playwright
from datetime import datetime
import json
import os

app = FastAPI()

@app.get("/search_flights")
def search_flights(
    origin: str = Query(..., example="Bangalore"),
    destination: str = Query(..., example="Delhi"),
    journey_date: str = Query(..., example="2025-11-05")  # format: YYYY-MM-DD
):
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # change to True for silent mode
        page = browser.new_page()
        page.goto("https://www.budgetticket.in/", timeout=60000)
        page.wait_for_load_state("networkidle")

        # Click the flight tab (if required)
        try:
            page.click("text=Flights")
        except:
            pass  # ignore if already open

        # Fill in the origin
        page.fill("input[placeholder='From']", origin)
        page.wait_for_timeout(1000)
        page.keyboard.press("Enter")

        # Fill in the destination
        page.fill("input[placeholder='To']", destination)
        page.wait_for_timeout(1000)
        page.keyboard.press("Enter")

        # Select date (open calendar and choose date)
        page.click("input[placeholder='Departure']")
        page.wait_for_timeout(1000)
        page.fill("input[placeholder='Departure']", journey_date)
        page.keyboard.press("Enter")

        # Click Search Flights button
        page.click("button.btn.btn-primary.shadow-none.btn-block.btn-sm")
        page.wait_for_load_state("networkidle")

        # Wait for flight results
        page.wait_for_selector(".flight-list-item, .flight-item, .result-card", timeout=60000)

        # Scrape visible flight results
        flights = page.query_selector_all(".flight-list-item, .flight-item, .result-card")
        for flight in flights:
            try:
                airline = flight.query_selector(".airline-name, .name") or None
                flight_no = flight.query_selector(".flight-no, .number") or None
                dep_time = flight.query_selector(".departure-time, .depart") or None
                arr_time = flight.query_selector(".arrival-time, .arrive") or None
                price = flight.query_selector(".price, .fare, .amount") or None

                results.append({
                    "airline_name": airline.inner_text().strip() if airline else "",
                    "flight_number": flight_no.inner_text().strip() if flight_no else "",
                    "departure_time": dep_time.inner_text().strip() if dep_time else "",
                    "arrival_time": arr_time.inner_text().strip() if arr_time else "",
                    "price": price.inner_text().strip() if price else "",
                    "searchdatetime": datetime.utcnow().isoformat(),
                    "origin": origin,
                    "destination": destination
                })
            except Exception as e:
                print("Error parsing flight:", e)

        browser.close()

    # Save to JSON file
    output_file = "flight_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    print(f"✅ Total flights extracted: {len(results)}")
    return {"total_flights": len(results), "flights": results}
