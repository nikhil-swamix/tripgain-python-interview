# # flight_search_automation_url.py
# from playwright.sync_api import sync_playwright
# import json
# import datetime
# import time

# def scrape_flights():
#     results = []

#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=False, slow_mo=300)
#         page = browser.new_page()

#         # Step 1: Open URL with search parameters (pre-filled)
#         search_url = (
#             "https://www.budgetticket.in/flights/"
#             "origin=BLR&destination=DEL&onward=21-10-2025&return=&type=DOMESTIC"
#             "&class=ECONOMY&adult=1&child=0&infant=0&direct=&discount=&nocache=&defence="
#             "&originName=bangalore&destinationName=delhi&BType=&student=&senior=&doctorsandnurse="
#         )
#         page.goto(search_url, timeout=60000)
#         page.wait_for_load_state("domcontentloaded")

#         # Step 2: Wait for flight results
#         page.wait_for_selector(".flight-card", timeout=60000)
#         page.wait_for_timeout(5000)  # extra wait for dynamic content

#         # Step 3: Extract flight info
#         flights = page.query_selector_all(".flight-card")
#         for flight in flights:
#             try:
#                 results.append({
#                     "airline": flight.query_selector(".airline-name").inner_text(),
#                     "flight_number": flight.query_selector(".flight-num").inner_text(),
#                     "departure": flight.query_selector(".departure-time").inner_text(),
#                     "arrival": flight.query_selector(".arrival-time").inner_text(),
#                     "price": flight.query_selector(".price").inner_text(),
#                     "origin": "Bangalore",
#                     "destination": "Delhi",
#                     "searchdatetime": datetime.datetime.utcnow().isoformat()
#                 })
#             except:
#                 continue

#         # Step 4: Save all flights (optional)
#         with open("flight_results.json", "w") as f:
#             json.dump(results, f, indent=2)
#         print(f"✅ Total Flights Extracted: {len(results)}")

#         # Step 5: Save first flight record separately
#         if results:
#             first_flight = results[0]
#             with open("first_flight.json", "w") as f:
#                 json.dump(first_flight, f, indent=2)
#             print("✅ First flight record saved to first_flight.json")
#             print("First flight details:", first_flight)
#         else:
#             print("⚠️ No flights found to save.")

#         browser.close()

#     return results

# # Manual testing
# if __name__ == "__main__":
#     scrape_flights()


from playwright.sync_api import sync_playwright
import json
import datetime

def scrape_flights_from_url():
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=200)
        page = browser.new_page()

        # Use pre-filled search URL
        search_url = (
            "https://www.budgetticket.in/flights/"
            "origin=BLR&destination=DEL&onward=21-10-2025&return=&type=DOMESTIC"
            "&class=ECONOMY&adult=1&child=0&infant=0&direct=&discount=&nocache=&defence="
            "&originName=bangalore&destinationName=delhi&BType=&student=&senior=&doctorsandnurse="
        )
        page.goto(search_url, timeout=60000)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_selector("div.col-12.col-md-12", timeout=60000)
        page.wait_for_timeout(5000)  # extra wait for dynamic content

        flight_cards = page.query_selector_all("div.col-12.col-md-12")

        for flight in flight_cards:
            try:
                airline = flight.query_selector("p.h6").inner_text()
                flight_number = flight.query_selector("p.mb-0.d-inline.d-lg-block").inner_text()
                departure = flight.query_selector("div.col-4.col-md-3.text-right span.h4").inner_text()
                arrival = flight.query_selector("div.col-4.col-md-3.text-left span.h4").inner_text()
                origin = flight.query_selector("div.col-4.col-md-3.text-right span.h6").inner_text()
                destination = flight.query_selector("div.col-4.col-md-3.text-left span.h6").inner_text()
                price_elem = flight.query_selector("p.lbl-huge") or flight.query_selector("span.lbl-medium")
                price = price_elem.inner_text() if price_elem else "N/A"

                results.append({
                    "airline": airline,
                    "flight_number": flight_number,
                    "departure": departure,
                    "arrival": arrival,
                    "origin": origin,
                    "destination": destination,
                    "price": price,
                    "searchdatetime": datetime.datetime.utcnow().isoformat()
                })
            except Exception as e:
                # skip if any field is missing
                continue

        if results:
            # Save first flight
            with open("first_flight.json", "w") as f:
                json.dump(results, f, indent=2)
            print("✅ First flight saved:", results)

        browser.close()
    return results

if __name__ == "__main__":
    scrape_flights_from_url()
