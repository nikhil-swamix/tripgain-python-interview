from playwright.sync_api import sync_playwright
import json

from fastapi import FastAPI

app = FastAPI()

print('Q1) Flight Search Automation (Screen Scraping)')

def question_1():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        url = 'https://www.budgetticket.in'

        page.goto(url,  wait_until="domcontentloaded")

        # Wait for both inputs to be available
        page.wait_for_selector("#anguScroll_value")

        # Select the first input (origin)
        origin_input = page.locator("#anguScroll_value").nth(0)
        origin_input.click()
        origin_input.fill("Bangalore")

        # Select the second input (destination)
        destination_input = page.locator("#anguScroll_value").nth(1)
        destination_input.click()
        destination_input.fill("Delhi")

        # Optional: Wait a second for dynamic suggestions (if any)
        page.wait_for_timeout(1000)

        # Click "Search Flight" button
        page.click('input[value="Search Flight"]')

        # Wait for next page to load
        page.wait_for_load_state('domcontentloaded')
        page.wait_for_timeout(5000)  # Let it load visually

        print("✅ Clicked Search — now on the results page (or search in progress).")


        browser.close()



def question_2():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        url = 'https://www.budgetticket.in/flights/origin=BLR&destination=DEL&onward=08-11-2025&return=&type=DOMESTIC&class=ECONOMY&adult=1&child=0&infant=0&direct=&discount=&nocache=&defence=&originName=bangalore&destinationName=delhi&BType=&student=&senior=&doctorsandnurse='

        page.goto(url)
        page.wait_for_load_state('domcontentloaded')
        page.wait_for_timeout(5000)  # Wait for results to load

        # Wait for at least one flight block to load
        page.wait_for_selector("div.row img.air-logo-md")

        # Select all top-level rows that represent flights
        flight_cards = page.query_selector_all("div.row:has(img.air-logo-md)")

        results = []

        for card in flight_cards:
            # Airline name
            airline_el = card.query_selector("p.h6.responsive-bold")
            airline_name = airline_el.inner_text().strip() if airline_el else None

            # Flight number
            flight_no_el = card.query_selector("p.mb-0.d-inline.d-lg-block.ng-binding")
            flight_number = flight_no_el.inner_text().strip() if flight_no_el else None

            # Departure time
            departure_el = card.query_selector("div.col-md-3.text-right span.h4.ng-binding")
            departure_time = departure_el.inner_text().strip() if departure_el else None

            # Arrival time
            arrival_el = card.query_selector("div.col-md-3.text-left span.h4.ng-binding")
            arrival_time = arrival_el.inner_text().strip() if arrival_el else None

            # Price
            price_el = card.query_selector("p.lbl-huge")
            price = price_el.inner_text().strip() if price_el else None

            # Duration
            duration_el = card.query_selector("span.responsive-dblock.text-extra-dark.font-weight-bold.ng-binding")
            duration = duration_el.inner_text().strip() if duration_el else None

            # Stops
            stop_el = card.query_selector("span.non-stopcolor")
            stops = stop_el.inner_text().strip() if stop_el else None

            results.append({
                "airline_name": airline_name,
                "flight_number": flight_number,
                "departure_time": departure_time,
                "arrival_time": arrival_time,
                "price": price,
                "duration": duration,
                "stops": stops
            })

        browser.close()

        with open("flight_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

        print(f"✅ Extracted {len(results)} flights → saved to flight_results.json")


question_2()