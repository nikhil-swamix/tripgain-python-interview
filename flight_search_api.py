

# import asyncio
# import json
# import uvicorn
# import re  # <-- Make sure to import re
# from fastapi import FastAPI
# from playwright.async_api import async_playwright
# from datetime import datetime, timezone, timedelta

# # --- Part 1: The Playwright Scraping Function (Q1, Q2, Q3) ---

# async def scrape_flights(origin: str, destination: str, journey_date: str) -> list:
#     """
#     Runs the Playwright scraper to search for flights and extract the results.
#     The journey_date parameter is accepted (for the API) but NOT used in this version.
#     """
#     print(f"Starting scraper for: {origin} to {destination} (Using default date)")
    
#     # --- DATE PARSING REMOVED AS REQUESTED ---

#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
        
#         try:
#             # --- Q1: Perform Search ---
#             await page.goto("https://www.budgetticket.in", timeout=60000)

#             # 1. Handle Origin (Fill and click autocomplete)
#             await page.locator("div[ng-model='OriginID'] input").first.fill(origin)
#             await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
#             await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
#                 has_text=re.compile(origin, re.IGNORECASE)
#             ).first.click()

#             # 2. Handle Destination (Fill and click autocomplete)
#             await page.locator("div[ng-model='DestinationID'] input").first.fill(destination)
#             await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
#             await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
#                 has_text=re.compile(destination, re.IGNORECASE)
#             ).first.click()

#             # --- 3. HANDLE DATE (REMOVED AS REQUESTED) ---
#             # The script will now use the default selected date (today).

#             # 4. Click Search
#             print("Origin and Destination selected. Clicking Search...")
#             await page.locator("input[value='Search']").first.click()

#             # 5. Wait for results to load
#             print("Waiting for results page to load...")
#             await page.wait_for_selector("div.search-overlay", state="detached", timeout=120000) 
            
#             # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
#             # !!! CRITICAL: THE SELECTORS BELOW ARE STILL GUESSES.      !!!
#             # !!! You may need to inspect the results page and update them.!!!
#             # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
            
#             FLIGHT_ROW_SELECTOR = "div[ng-repeat*='flight in']" # Main container for one flight
#             await page.wait_for_selector(FLIGHT_ROW_SELECTOR, state="visible", timeout=60000)

#             # --- Q2: Extract Details ---
#             AIRLINE_SELECTOR = "span[ng-bind*='airlineName']"   # GUESS
#             FLIGHT_NUM_SELECTOR = "span[ng-bind*='flightNumber']" # GUESS
#             DEPART_TIME_SELECTOR = "span[ng-bind*='departureTime']" # GUESS
#             ARRIV_TIME_SELECTOR = "span[ng-bind*='arrivalTime']"   # GUESS
#             PRICE_SELECTOR = "span[ng-bind*='Price']"          # GUESS

#             print("Scraping results...")
#             flight_results = []
            
#             # --- Q3: Add Extra Fields ---
#             search_time_utc = datetime.now(timezone.utc).isoformat()
            
#             flight_cards = await page.locator(FLIGHT_ROW_SELECTOR).all()

#             for card in flight_cards:
#                 try:
#                     airline = (await card.locator(AIRLINE_SELECTOR).first.text_content() or "").strip()
#                     flight_number = (await card.locator(FLIGHT_NUM_SELECTOR).first.text_content() or "").strip()
#                     departure = (await card.locator(DEPART_TIME_SELECTOR).first.text_content() or "").strip()
#                     arrival = (await card.locator(ARRIV_TIME_SELECTOR).first.text_content() or "").strip()
#                     price = (await card.locator(PRICE_SELECTOR).first.text_content() or "").strip()

#                     if airline and price: 
#                         flight_data = {
#                             "airline": airline,
#                             "flight_number": flight_number,
#                             "departure": departure,
#                             "arrival": arrival,
#                             "price": price,
#                             "origin": origin,
#                             "destination": destination,
#                             "searchdatetime": search_time_utc
#                         }
#                         flight_results.append(flight_data)
                
#                 except Exception as e:
#                     print(f"Error scraping one flight card: {e}")

#             await browser.close()
#             print(f"Scraping complete. Found {len(flight_results)} flights.")
#             return flight_results

#         except Exception as e:
#             print(f"An error occurred during scraping: {e}")
#             await browser.close()
#             return [] 

# # --- Part 2: The FastAPI Application (Q5) ---

# app = FastAPI()

# @app.get("/flight-search")
# async def get_flight_search(origin: str, destination: str, journey_date: str):
#     """
#     API Endpoint to run the scraper.
#     Example: /flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-08
#     """
#     # Note: journey_date is passed but not used by the scraper, per user request
#     results = await scrape_flights(origin, destination, journey_date)
#     return results

# # --- Part 3: Standalone Runner (Q4) ---

# async def run_standalone_and_save():
#     """
#     Runs the scraper for the specific task and saves the JSON file.
#     """
#     origin = "Bangalore"
#     destination = "Delhi"
#     # We use today's date (which is the default on the site)
#     today_date = datetime.now().strftime("%Y-%m-%d")
    
#     results = await scrape_flights(origin, destination, today_date)
    
#     if results:
#         with open("flight_results.json", "w") as f:
#             json.dump(results, f, indent=2)
        
#         print(f"\n--- Q4 ---")
#         print(f"Successfully saved results to flight_results.json")
#         print(f"Total Flights Extracted: {len(results)}")
#     else:
#         print("\n--- Q4 ---")
#         print("Scraper returned no results. 'flight_results.json' not created.")

# # --- Main execution ---
# if __name__ == "__main__":
    
#     print("--- Running Standalone Scraper (Q1-Q4) ---")
#     asyncio.run(run_standalone_and_save())
    
#     print("\n--- Starting FastAPI Server (Q5) ---")
#     print(f"curl 'http://127.0.0.1:8000/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-08'")
#     print("\nStarting server on http://127.0.0.1:8000 (Press CTRL+C to stop)")
#     uvicorn.run(app, host="127.0.0.1", port=8000)
# import asyncio
# import json
# import uvicorn
# import re
# from fastapi import FastAPI
# from playwright.async_api import async_playwright
# from datetime import datetime, timezone, timedelta

# # --- Part 1: The Playwright Scraping Function (Q1, Q2, Q3) ---

# async def scrape_flights(origin: str, destination: str, journey_date: str) -> list:
#     """
#     Runs the Playwright scraper to search for flights and extract the results.
#     The journey_date parameter is accepted (for the API) but NOT used in this version.
#     """
    
#     # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
#     # !!!               SELECTORS UPDATED (NOV 8)               !!!
#     # !!!   These are based on the HTML you provided.           !!!
#     # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    
#     # Q1: The selector for the entire box of ONE flight result
#     # We use the exact ng-repeat from your HTML
#     FLIGHT_ROW_SELECTOR = "div[ng-repeat*='TripFlights in ShowOnwardTrips']"
    
#     # Q2-Q6: Selectors for data *INSIDE* the row selector above
    
#     # We find the <p> with 'h6' class that is VISIBLE (ng-show="BookingType =='ONE_WAY' ")
#     AIRLINE_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY']"
    
#     # We find the <p> tag that is the *next sibling* of the visible airline name
#     FLIGHT_NUM_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY'] + p"
    
#     # Finds the <span> with the time, inside the departure <div>
#     DEPART_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-right'] span[ng-show='!Timechange']"
    
#     # Finds the <span> with the time, inside the arrival <div>
#     ARRIV_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-left'] span[ng-show='!Timechange']"
    
#     # Finds the <p> tag with the 'lbl-huge' class for the price
#     PRICE_SELECTOR = "p[class*='lbl-huge']"


#     print(f"Starting scraper for: {origin} to {destination} (Using default date)")

#     async with async_playwright() as p:
#         # headless=False lets you watch
#         browser = await p.chromium.launch(headless=False) 
#         page = await browser.new_page()
        
#         try:
#             # --- Q1: Perform Search ---
#             await page.goto("https://www.budgetticket.in", timeout=60000)

#             # 1. Handle Origin
#             await page.locator("div[ng-model='OriginID'] input").first.fill(origin)
#             await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
#             await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
#                 has_text=re.compile(origin, re.IGNORECASE)
#             ).first.click()

#             # 2. Handle Destination
#             await page.locator("div[ng-model='DestinationID'] input").first.fill(destination)
#             await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
#             await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
#                 has_text=re.compile(destination, re.IGNORECASE)
#             ).first.click()

#             # 3. Click Search
#             print("Origin and Destination selected. Clicking Search...")
#             await page.locator("input[value='Search']").first.click()

#             # 5. Wait for results to load
#             print("Waiting for results page to load...")
#             await page.wait_for_selector("div.search-overlay", state="detached", timeout=120000) 
            
#             # This is the line that failed. It now uses the CORRECT selector.
#             print(f"Waiting for flight row: {FLIGHT_ROW_SELECTOR}")
#             await page.wait_for_selector(FLIGHT_ROW_SELECTOR, state="visible", timeout=60000)

#             # --- Q2: Extract Details ---
#             print("Scraping results...")
#             flight_results = []
            
#             # --- Q3: Add Extra Fields ---
#             search_time_utc = datetime.now(timezone.utc).isoformat()
            
#             flight_cards = await page.locator(FLIGHT_ROW_SELECTOR).all()
#             print(f"Found {len(flight_cards)} flight cards.")

#             for i, card in enumerate(flight_cards):
#                 try:
#                     # print(f"Scraping card {i+1}...") # Uncomment for debugging
#                     airline = (await card.locator(AIRLINE_SELECTOR).first.text_content() or "").strip()
#                     flight_number = (await card.locator(FLIGHT_NUM_SELECTOR).first.text_content() or "").strip()
#                     departure = (await card.locator(DEPART_TIME_SELECTOR).first.text_content() or "").strip()
#                     arrival = (await card.locator(ARRIV_TIME_SELECTOR).first.text_content() or "").strip()
#                     price = (await card.locator(PRICE_SELECTOR).first.text_content() or "").strip()

#                     # Clean up the arrival time, which might have extra text
#                     arrival = arrival.split(' ')[0].strip() # "23:20 " -> "23:20"

#                     if airline and price: 
#                         flight_data = {
#                             "airline": airline,
#                             "flight_number": flight_number,
#                             "departure": departure,
#                             "arrival": arrival,
#                             "price": price,
#                             "origin": origin,
#                             "destination": destination,
#                             "searchdatetime": search_time_utc
#                         }
#                         flight_results.append(flight_data)
#                     else:
#                         print(f"Card {i+1} had missing airline or price.")
                
#                 except Exception as e:
#                     print(f"Error scraping one flight card (Card {i+1}): {e}.")

#             await browser.close()
#             print(f"Scraping complete. Found {len(flight_results)} valid flights.")
#             return flight_results

#         except Exception as e:
#             print(f"An error occurred during scraping: {e}")
#             await browser.close()
#             return [] 

# # --- Part 2: The FastAPI Application (Q5) ---

# app = FastAPI()

# @app.get("/flight-search")
# async def get_flight_search(origin: str, destination: str, journey_date: str):
#     results = await scrape_flights(origin, destination, journey_date)
#     return results

# # --- Part 3: Standalone Runner (Q4) ---

# async def run_standalone_and_save():
#     origin = "Bangalore"
#     destination = "Delhi"
#     today_date = datetime.now().strftime("%Y-m-%d")
    
#     results = await scrape_flights(origin, destination, today_date)
    
#     if results:
#         with open("flight_results.json", "w") as f:
#             json.dump(results, f, indent=2)
        
#         print(f"\n--- Q4 ---")
#         print(f"Successfully saved results to flight_results.json")
#         print(f"Total Flights Extracted: {len(results)}")
#     else:
#         print("\n--- Q4 ---")
#         print("Scraper returned no results. 'flight_results.json' not created.")

# # --- Main execution ---
# if __name__ == "__main__":
    
#     print("--- Running Standalone Scraper (Q1-Q4) ---")
#     asyncio.run(run_standalone_and_save())
    
#     print("\n--- Starting FastAPI Server (Q5) ---")
#     print(f"curl 'http://127.0.0.1:8000/flight-search?origin=Bangalore&destination=Delhi&journey_date=2025-11-08'")
#     print("\nStarting server on http://127.0.0.1:8000 (Press CTRL+C to stop)")
#     uvicorn.run(app, host="127.0.0.1", port=8000)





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