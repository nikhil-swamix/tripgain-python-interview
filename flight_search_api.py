from fastapi import FastAPI, Query
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError
from datetime import datetime, timezone
import json, re
from pathlib import Path

app = FastAPI()

# Global variables to keep browser alive
playwright_instance = None
browser_context = None
current_page = None  # Keep track of the current page

# Regex helpers
RUPEE_RX = re.compile(r"[₹$]\s?[\d,]+(?:\.\d+)?")
FLTNUM_RX = re.compile(r"\b[A-Z]{1,2}-?\d{2,4}\b")
TIME_RX   = re.compile(r"\b\d{1,2}:\d{2}\b")

def clean(s):
    return re.sub(r"\s+", " ", s).strip()

def select_city(page, index, city):
    """Selects city correctly without accidentally choosing Guwahati."""
    box = page.locator("#anguScroll_value").nth(index)
    box.click()
    box.fill(city)
    dropdown_item = page.locator("#anguScroll_dropdown div").filter(has_text=city)
    if dropdown_item.count() > 0:
        dropdown_item.first.click()
    else:
        page.keyboard.press("Enter")

def get_browser_context():
    """Get or create a persistent browser context that stays open."""
    global playwright_instance, browser_context
    
    if browser_context is None:
        playwright_instance = sync_playwright().start()
        browser_context = playwright_instance.chromium.launch_persistent_context(
            user_data_dir="/tmp/budgetticket-profile",
            executable_path="/usr/bin/google-chrome-stable",
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-default-browser-check",
                "--no-first-run",
                "--window-size=1366,768"
            ]
        )
        print("✓ Browser launched and will stay open")
    
    return browser_context

def scrape_flights(origin: str, destination: str, journey_date=None):
    global current_page
    flights = []
    
    # Use the persistent browser context (doesn't close!)
    context = get_browser_context()
    
    # Reuse the same page if it exists, otherwise create new one
    if current_page is None or current_page.is_closed():
        current_page = context.new_page()
        print("✓ Created new browser tab")
    else:
        print("✓ Reusing existing browser tab")
    
    page = current_page
    page.goto("https://www.budgetticket.in", timeout=120000)
    page.wait_for_load_state("networkidle")

    # Select origin + destination (correctly)
    select_city(page, 0, origin)
    select_city(page, 1, destination)

    # Date picker (simple future navigation)
    page.locator("label.datepicker.search-date").first.click()
    for _ in range(5):
        page.keyboard.press("ArrowRight")
    page.keyboard.press("Enter")

    # Search button
    page.get_by_role("button", name=re.compile("search", re.I)).first.click()

    # Wait for flight rows
    try:
        page.wait_for_selector("div[id^='Flight_']", timeout=45000)
    except PWTimeoutError:
        print("No flights found.")
        # DO NOT close page - keep it visible even if no flights
        return flights

    # Extract flights
    cards = page.locator("div[id^='Flight_']").all()

    for card in cards:
        txt = clean(card.inner_text())

        # Airline
        airline = ""
        a = card.locator("p.h6.responsive-bold:visible")
        if a.count() > 0:
            airline = clean(a.first.inner_text())

        # Flight number
        fn = FLTNUM_RX.search(txt)
        flight_number = fn.group(0) if fn else ""

        # Times
        times = TIME_RX.findall(txt)
        departure = times[0] if len(times) > 0 else ""
        arrival   = times[1] if len(times) > 1 else ""

        # Price
        price = ""
        price_loc = card.locator("p, span").filter(has_text=re.compile(r"[₹$]\s?\d"))
        if price_loc.count() > 0:
            price = clean(price_loc.first.inner_text())
        else:
            m = RUPEE_RX.search(txt)
            price = m.group(0) if m else ""

        flights.append({
            "airline": airline,
            "flight_number": flight_number,
            "departure": departure,
            "arrival": arrival,
            "price": price,
            "origin": origin,
            "destination": destination,
            "searchdatetime": datetime.now(timezone.utc).isoformat(timespec="seconds")
        })

    # Save JSON
    Path("flight_results.json").write_text(json.dumps(flights, indent=2, ensure_ascii=False), encoding="utf-8")

    # Print flights to terminal
    print("\n--- FLIGHTS FOUND ---")
    for f in flights:
        print(f)
    print(f"\nTotal Flights Extracted: {len(flights)}")

    # DO NOT close the page - keep the website visible!
    # page.close()  # COMMENTED OUT - website stays open
    
    print("\n✓ Browser is STILL OPEN with the website visible")
    print("✓ You can interact with the page manually if needed")
    print("✓ Press Ctrl+C to stop the API and close browser\n")

    return flights


@app.on_event("shutdown")
def shutdown_event():
    """Close browser when FastAPI shuts down."""
    global playwright_instance, browser_context
    if browser_context:
        browser_context.close()
        print("✓ Browser closed")
    if playwright_instance:
        playwright_instance.stop()
        print("✓ Playwright stopped")


@app.get("/flight-search")
def flight_search(
    origin: str = Query(...),
    destination: str = Query(...),
    journey_date: str = Query(None)
):
    """
    Search for flights between two cities.
    
    Example: http://localhost:8000/flight-search?origin=Delhi&destination=Mumbai
    """
    return scrape_flights(origin, destination, journey_date)


@app.get("/")
def root():
    return {
        "message": "Flight Scraper API - Browser stays open!",
        "endpoint": "/flight-search",
        "example": "/flight-search?origin=Delhi&destination=Mumbai",
        "note": "Browser will stay open between requests. Press Ctrl+C to stop."
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
