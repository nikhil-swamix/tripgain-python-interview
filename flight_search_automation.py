import asyncio
import json
from datetime import datetime
from playwright.async_api import async_playwright

async def scrape_flights(origin, destination, journey_date):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://www.budgetticket.in/")

        # --------- Select Origin ---------
        await page.fill('input[placeholder="From"]', origin)
        await page.wait_for_selector('ul[role="listbox"] li')
        await page.click('ul[role="listbox"] li')

        # --------- Select Destination ---------
        await page.fill('input[placeholder="To"]', destination)
        await page.wait_for_selector('ul[role="listbox"] li')
        await page.click('ul[role="listbox"] li')

        # --------- Select Journey Date ---------
        await page.click('input[name="departure"]')
        date_selector = f'div.DayPicker-Day[aria-label*="{journey_date}"]'
        await page.click(date_selector)

        # --------- Click Search ---------
        await page.click('button[type="submit"]')

        # --------- Wait for results ---------
        await page.wait_for_selector(".searchResultItem")

        # --------- Extract flight details ---------
        flights = []
        results = await page.query_selector_all(".searchResultItem")
        for flight in results:
            airline = await flight.query_selector_eval(".airlineName", "el => el.textContent")
            flight_number = await flight.query_selector_eval(".flightNumber", "el => el.textContent")
            departure = await flight.query_selector_eval(".depTime", "el => el.textContent")
            arrival = await flight.query_selector_eval(".arrTime", "el => el.textContent")
            price = await flight.query_selector_eval(".price", "el => el.textContent")

            # --------- Click 'Book' Button ---------
            try:
                book_button = await flight.query_selector('button:has-text("Book")')
                if book_button:
                    await book_button.click()
                    # Wait for booking modal or next page
                    await page.wait_for_timeout(2000)  # wait 2 sec for modal to load
            except:
                pass

            flights.append({
                "airline": airline.strip(),
                "flight_number": flight_number.strip(),
                "departure": departure.strip(),
                "arrival": arrival.strip(),
                "price": price.strip(),
                "origin": origin,
                "destination": destination,
                "searchdatetime": datetime.utcnow().isoformat() + "Z"
            })

        # Save to JSON
        with open("flight_results.json", "w", encoding="utf-8") as f:
            json.dump(flights, f, ensure_ascii=False, indent=4)

        print(f"Total Flights Extracted: {len(flights)}")
        await browser.close()
        return flights

# Run script example
if __name__ == "__main__":
    origin = "Bangalore"
    destination = "Delhi"
    journey_date = "2025-10-18"
    asyncio.run(scrape_flights(origin, destination, journey_date))
