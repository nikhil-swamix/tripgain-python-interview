import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def scrape_flights(origin, destination, journey_date, headless):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=40)

        # ✅ Force desktop mode so search button always visible
        context = browser.new_context(
            viewport={"width": 1400, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )
        page = context.new_page()

        page.goto("https://www.budgetticket.in", timeout=60000)

        # ------------------------ ORIGIN ------------------------
        origin_input = page.locator("div.airfly.select_box").nth(0).locator("input[placeholder='Select Origin City']")
        origin_input.click()
        origin_input.fill("")
        origin_input.type(origin.upper(), delay=120)

        page.wait_for_timeout(600)
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Enter")

        # ------------------------ DESTINATION ------------------------
        dest_input = page.locator("div.airfly.select_box").nth(1).locator("input[placeholder='Select Destination City']")
        dest_input.click()
        dest_input.fill("")
        dest_input.type(destination.upper(), delay=120)

        page.wait_for_timeout(600)
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Enter")

        # ✅ CLICK SEARCH (desktop-only button)
        search_btn = page.locator("//input[@type='submit' and @value='Search']").first
        search_btn.click()

        # ✅ Wait for results
        page.wait_for_selector("div[id^='Flight_']", timeout=30000)
        page.wait_for_timeout(5000)

        # ✅ Scroll for lazy-loaded flights
        prev_count = -1
        while True:
            page.evaluate("window.scrollBy(0, 800)")
            page.wait_for_timeout(500)

            current_count = page.locator("div[id^='Flight_']").count()
            if current_count == prev_count:
                break
            prev_count = current_count

        flight_cards = page.locator("div[id^='Flight_']")
        total = flight_cards.count()

        results = []
        now_utc = datetime.utcnow().isoformat() + "Z"

        for i in range(total):
            card = flight_cards.nth(i)

            airline = card.locator("p.h6.responsive-bold").first.inner_text()
            flight_no = card.locator("p.d-inline.d-lg-block").first.inner_text()
            departure_time = card.locator("div.col-4.col-md-3 span.text-mild-dark").first.inner_text()
            arrival_time = card.locator("div.col-4.col-md-3.text-left span.text-mild-dark").first.inner_text()
            price = card.locator("p.h4, p.text-primary.h4").first.inner_text()

            results.append({
                "airline": airline.strip(),
                "flight_number": flight_no.strip(),
                "departure": departure_time.strip(),
                "arrival": arrival_time.strip(),
                "price": price.replace("₹", "").strip(),
                "origin": origin,
                "destination": destination,
                "searchdatetime": now_utc
            })

        # Save to JSON
        with open("flight_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4, ensure_ascii=False)

        browser.close()

        return results
