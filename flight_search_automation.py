# flight_search_automation.py

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError
from datetime import datetime, timezone
import re, json, argparse
from pathlib import Path

RUPEE_RX = re.compile(r"[₹$]\s?[\d,]+(?:\.\d+)?")
FLTNUM_RX = re.compile(r"\b[A-Z]{1,2}-?\d{2,4}\b")
TIME_RX   = re.compile(r"\b\d{1,2}:\d{2}\b")

def clean(s): return re.sub(r"\s+", " ", s).strip()

def select_city(page, index, city):
    box = page.locator("#anguScroll_value").nth(index)
    box.click()
    box.fill(city)
    page.locator("#anguScroll_dropdown div").filter(has_text=city).first.click()

def scrape_flights(origin, destination, journey_date=None):
    flights = []

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir="/tmp/budgetticket-profile",
            executable_path="/usr/bin/google-chrome-stable",   # Arch Linux Chrome
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-default-browser-check",
                "--no-first-run",
            ]
        )

        page = context.new_page()
        page.goto("https://www.budgetticket.in", timeout=120000)
        page.wait_for_load_state("networkidle")

        select_city(page, 0, origin)
        select_city(page, 1, destination)

        page.locator("label.datepicker.search-date").first.click()
        for _ in range(5):
            page.keyboard.press("ArrowRight")
        page.keyboard.press("Enter")

        page.get_by_role("button", name=re.compile("search", re.I)).first.click()

        try:
            page.wait_for_selector("div[id^='Flight_']", timeout=45000)
        except PWTimeoutError:
            print("No flights found.")
            context.close()
            return []

        cards = page.locator("div[id^='Flight_']").all()

        for card in cards:
            txt = clean(card.inner_text())

            airline = card.locator("p.h6.responsive-bold:visible").first.inner_text().strip() if card.locator("p.h6.responsive-bold:visible").count() > 0 else ""

            fn = FLTNUM_RX.search(txt)
            flight_number = fn.group(0) if fn else ""

            times = TIME_RX.findall(txt)
            departure = times[0] if len(times) > 0 else ""
            arrival = times[1] if len(times) > 1 else ""

            price = ""
            p_loc = card.locator("p, span").filter(has_text=re.compile(r"[₹$]\s?\d"))
            if p_loc.count() > 0:
                price = clean(p_loc.first.inner_text())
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

        context.close()

    Path("flight_results.json").write_text(
        json.dumps(flights, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    # Print results in terminal
    print("\nExtracted Flights:")
    for f in flights:
        print(f)

    print(f"\nTotal Flights Extracted: {len(flights)}")

    return flights


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--origin", required=True)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--journey_date", required=False)
    args = parser.parse_args()

    scrape_flights(args.origin, args.destination, args.journey_date)

if __name__ == "__main__":
    main()

