
import json
from datetime import datetime

from playwright.sync_api import sync_playwright


def scrape_flight_data(origin: str, destination: str, journey_date: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://www.budgetticket.in", timeout=60000)

        page.type("input[placeholder='Select Origin City']", origin)
        page.wait_for_timeout(1000)
        page.keyboard.press("Enter")

        page.type("input[placeholder='Select Destination City']", destination)
        page.wait_for_timeout(1000)
        page.keyboard.press("Enter")

        page.wait_for_selector("input[type=submit]")
        page.click("input[type=submit]")
        page.wait_for_timeout(10000)

        page.wait_for_selector("[id^='Flight_']")

        # select all the cards whose id starts with Flight_
        cards = page.query_selector_all("[id^='Flight_']")
        results = []

        for element in cards:
            try:
                airline_details = list(element.query_selector("div.d-flex.justify-content-start").inner_text().strip().split("\n"))
                airline_name = airline_details[0]
                flight_number = airline_details[-1]

                departure_details = list(element.query_selector("div.col-4.col-md-3.text-right.p-0").inner_text().strip().split("\n"))
                departure_time = departure_details[1]
                
                arrival_details = list(element.query_selector("div.col-4.col-md-3.text-left.p-0").inner_text().strip().split("\n"))
                arrival_time = arrival_details[1]

                price = element.query_selector("p.text-gray.roboto_font.mb-0.text-primary.ng-binding.ng-scope.h4").inner_text().strip()

                results.append({
                    "airline_name": airline_name,
                    "flight_number": flight_number,
                    "departure_time": departure_time,
                    "arrival_time": arrival_time,
                    "price": price
                })

            except Exception as e:
                print(f"Skipping card due to error: {str(e)}")
                continue

        output = {
            "searchdatetime": datetime.now().isoformat(),
            "origin": origin,
            "destination": destination,
            "journey_date": journey_date,
            "flights": results,
            "total_flights": len(results)
        }

        with open("flight_data.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=4)

        browser.close()
        
        return output
