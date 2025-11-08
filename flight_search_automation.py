# import asyncio
# import json
# import re
# import sys
# from playwright.async_api import async_playwright
# from datetime import datetime, timezone, timedelta

# async def scrape_flights(origin: str, destination: str, journey_date: str) -> list:
#     """
#     Runs the Playwright scraper to search for flights and extract the results.
#     The journey_date parameter is accepted but NOT used; it uses the default date.
#     """
    
#     # --- Corrected Selectors (Based on your HTML) ---
    
#     # 1. The selector for the entire box of ONE flight result
#     FLIGHT_ROW_SELECTOR = "div[ng-repeat*='TripFlights in ShowOnwardTrips']"
    
#     # 2. Airline Name: The <p> with 'h6' class that is VISIBLE
#     AIRLINE_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY']"
    
#     # 3. Flight Number: The <p> tag that is the *next sibling* (+) of the airline name
#     FLIGHT_NUM_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY'] + p"
    
#     # 4. Departure Time: The <span> with the time, inside the departure <div>
#     DEPART_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-right'] span[ng-show='!Timechange']"
    
#     # 5. Arrival Time: The <span> with the time, inside the arrival <div>
#     ARRIV_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-left'] span[ng-show='!Timechange']"
    
#     # 6. Price: The <p> tag with the 'lbl-huge' class
#     PRICE_SELECTOR = "p[class*='lbl-huge']"


#     print(f"Starting scraper for: {origin} to {destination} (Using default date)")

#     async with async_playwright() as p:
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
#                     airline = (await card.locator(AIRLINE_SELECTOR).first.text_content() or "").strip()
#                     flight_number = (await card.locator(FLIGHT_NUM_SELECTOR).first.text_content() or "").strip()
#                     departure = (await card.locator(DEPART_TIME_SELECTOR).first.text_content() or "").strip()
#                     arrival = (await card.locator(ARRIV_TIME_SELECTOR).first.text_content() or "").strip()
#                     price = (await card.locator(PRICE_SELECTOR).first.text_content() or "").strip()

#                     # Clean up the arrival time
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

# async def run_standalone_and_save():
#     """
#     (Q4) Runs the scraper for the specific task and saves the JSON file.
#     """
#     origin = "Bangalore"
#     destination = "Delhi"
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
#     # This runs the standalone script (Q1-Q4)
    
#     # A small fix for asyncio errors on Windows
#     if sys.platform == "win32":
#         asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
#     print("--- Running Standalone Scraper (Q1-Q4) ---")
#     asyncio.run(run_standalone_and_save())




import asyncio
import json
import re
import sys
from playwright.async_api import async_playwright
from datetime import datetime, timezone, timedelta

async def scrape_flights(origin: str, destination: str, journey_date: str) -> list:
    """
    Runs the Playwright scraper to search for flights and extract the results.
    The journey_date parameter is accepted but NOT used; it uses the default date.
    """
    
    # --- Corrected Selectors (Based on your HTML) ---
    FLIGHT_ROW_SELECTOR = "div[ng-repeat*='TripFlights in ShowOnwardTrips']"
    AIRLINE_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY']"
    FLIGHT_NUM_SELECTOR = "p.h6.responsive-bold[ng-show*='ONE_WAY'] + p"
    DEPART_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-right'] span[ng-show='!Timechange']"
    ARRIV_TIME_SELECTOR = "div[class*='col-4 col-md-3 text-left'] span[ng-show='!Timechange']"
    PRICE_SELECTOR = "p[class*='lbl-huge']"


    print(f"Starting scraper for: {origin} to {destination} (Using default date)")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False) 
        page = await browser.new_page()
        print(page)
        try:
            # --- Q1: Perform Search ---
            await page.goto("https://www.budgetticket.in", timeout=60000)

            # 1. Handle Origin
            await page.locator("div[ng-model='OriginID'] input").first.fill(origin)
            await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
            await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
                has_text=re.compile(origin, re.IGNORECASE)
            ).first.click()

            # 2. Handle Destination
            await page.locator("div[ng-model='DestinationID'] input").first.fill(destination)
            await page.wait_for_selector("div[id='anguScroll_dropdown']:visible")
            await page.locator("div[id='anguScroll_dropdown'] [ng-repeat*='result in results']:visible").filter(
                has_text=re.compile(destination, re.IGNORECASE)
            ).first.click()

            # 3. Click Search
            print("Origin and Destination selected. Clicking Search...")
            await page.locator("input[value='Search']").first.click()

            # 5. Wait for results to load
            print("Waiting for results page to load...")
            await page.wait_for_selector("div.search-overlay", state="detached", timeout=120000) 
            
            print(f"Waiting for flight row: {FLIGHT_ROW_SELECTOR}")
            await page.wait_for_selector(FLIGHT_ROW_SELECTOR, state="visible", timeout=60000)

            # --- START OF FIX ---
            # The page lazy-loads. Wait for more flights to pop in.
            # We'll wait for the 5th flight row to appear, but with a short timeout.
            # If it fails (e.g., only 3 flights), it will just continue.
            print("Waiting for more flights to load...")
            try:
                # Wait for the 5th flight card to be visible
                await page.locator(FLIGHT_ROW_SELECTOR).nth(4).wait_for(state="visible", timeout=10000)
                print("Found 5 or more flights.")
            except Exception:
                print("Fewer than 5 flights found. Proceeding with visible results.")
            # --- END OF FIX ---

            # --- Q2: Extract Details ---
            print("Scraping results...")
            flight_results = []
            
            # --- Q3: Add Extra Fields ---
            search_time_utc = datetime.now(timezone.utc).isoformat()
            
            flight_cards = await page.locator(FLIGHT_ROW_SELECTOR).all()
            print(f"Found {len(flight_cards)} flight cards.")

            for i, card in enumerate(flight_cards):
                try:
                    airline = (await card.locator(AIRLINE_SELECTOR).first.text_content() or "").strip()
                    flight_number = (await card.locator(FLIGHT_NUM_SELECTOR).first.text_content() or "").strip()
                    departure = (await card.locator(DEPART_TIME_SELECTOR).first.text_content() or "").strip()
                    arrival = (await card.locator(ARRIV_TIME_SELECTOR).first.text_content() or "").strip()
                    price = (await card.locator(PRICE_SELECTOR).first.text_content() or "").strip()

                    # Clean up the arrival time
                    arrival = arrival.split(' ')[0].strip() # "23:20 " -> "23:20"

                    if airline and price: 
                        flight_data = {
                            "airline": airline,
                            "flight_number": flight_number,
                            "departure": departure,
                            "arrival": arrival,
                            "price": price,
                            "origin": origin,
                            "destination": destination,
                            "searchdatetime": search_time_utc
                        }
                        flight_results.append(flight_data)
                    else:
                        print(f"Card {i+1} had missing airline or price.")
                
                except Exception as e:
                    print(f"Error scraping one flight card (Card {i+1}): {e}.")

            await browser.close()
            print(f"Scraping complete. Found {len(flight_results)} valid flights.")
            return flight_results

        except Exception as e:
            print(f"An error occurred during scraping: {e}")
            await browser.close()
            return [] 

async def run_standalone_and_save():
    """
    (Q4) Runs the scraper for the specific task and saves the JSON file.
    """
    origin = "Bangalore"
    destination = "Delhi"
    today_date = datetime.now().strftime("%Y-%m-%d")
    
    results = await scrape_flights(origin, destination, today_date)
    
    if results:
        with open("flight_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        print(f"\n--- Q4 ---")
        print(f"Successfully saved results to flight_results.json")
        print(f"Total Flights Extracted: {len(results)}")
    else:
        print("\n--- Q4 ---")
        print("Scraper returned no results. 'flight_results.json' not created.")

# --- Main execution ---
if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    print("--- Running Standalone Scraper (Q1-Q4) ---")
    asyncio.run(run_standalone_and_save())