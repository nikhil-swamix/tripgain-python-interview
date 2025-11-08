"""Automation utilities for scraping BudgetTicket flight data with Playwright."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable, List, Sequence

from playwright.async_api import (
    Browser,
    BrowserContext,
    Frame,
    Locator,
    Page,
    TimeoutError as PlaywrightTimeoutError,
    async_playwright,
)

BASE_URL = "https://www.budgetticket.in/"
RESULTS_FILE = Path(__file__).with_name("flight_results.json")


class FlightSearchError(RuntimeError):
    """Raised when the BudgetTicket search flow cannot be completed."""


@dataclass(frozen=True)
class FlightSearchParams:
    origin: str
    destination: str
    journey_date: date

    @classmethod
    def create(cls, origin: str, destination: str, journey_date: str | date) -> "FlightSearchParams":
        """Factory that accepts common string inputs."""
        origin_clean = cls._normalize_city(origin)
        destination_clean = cls._normalize_city(destination)
        parsed_date = cls._parse_date(journey_date)
        cls._validate_future_date(parsed_date)
        return cls(origin_clean, destination_clean, parsed_date)

    @staticmethod
    def _normalize_city(value: str) -> str:
        if not value or not value.strip():
            raise ValueError("City values cannot be empty.")
        return value.strip().title()

    @staticmethod
    def _parse_date(value: str | date) -> date:
        if isinstance(value, date):
            return value
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("journey_date must be provided as YYYY-MM-DD.") from exc

    @staticmethod
    def _validate_future_date(value: date) -> None:
        if value <= date.today():
            raise ValueError("journey_date must be a future date.")


@dataclass
class FlightResult:
    airline: str
    flight_number: str
    departure: str
    arrival: str
    price: str
    origin: str
    destination: str
    searchdatetime: str

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["searchdatetime"] = self.searchdatetime
        return payload


PageContext = Page | Frame
LocatorFactory = Callable[[PageContext], Locator]


def _by_selector(selector: str) -> LocatorFactory:
    return lambda page: page.locator(selector)


def _by_placeholder(text: str | re.Pattern[str]) -> LocatorFactory:
    return lambda page: page.get_by_placeholder(text)


def _by_label(text: str | re.Pattern[str]) -> LocatorFactory:
    return lambda page: page.get_by_label(text)


def _by_role(name: str | re.Pattern[str]) -> LocatorFactory:
    return lambda page: page.get_by_role("button", name=name)


ORIGIN_LOCATORS: Sequence[LocatorFactory] = (
    _by_selector("input#anguScroll_value[placeholder*='Origin']"),
    _by_selector("input#anguScroll_value[placeholder*='origin']"),
    _by_selector("input[placeholder*='Select Origin']"),
    _by_selector("input[placeholder*='Select origin']"),
    _by_selector("input[name='FromSector_text']"),
    _by_selector("input[name='FromSector_show']"),
    _by_selector("#FromSector"),
    _by_selector("input[id*='From']"),
    _by_selector("input[name*='From']"),
    _by_selector("input[name*='from']"),
    _by_selector("input[data-testid='source-input']"),
    _by_selector("input[placeholder*='From']"),
    _by_selector("input[placeholder*='from']"),
    _by_placeholder(re.compile("origin", re.I)),
    _by_placeholder(re.compile("from", re.I)),
    _by_label(re.compile("from", re.I)),
)

DESTINATION_LOCATORS: Sequence[LocatorFactory] = (
    _by_selector("input#anguScroll_value[placeholder*='Destination']"),
    _by_selector("input#anguScroll_value[placeholder*='destination']"),
    _by_selector("input[placeholder*='Select Destination']"),
    _by_selector("input[placeholder*='Select destination']"),
    _by_selector("input[name='Editbox13_show']"),
    _by_selector("input[name='Editbox13_text']"),
    _by_selector("#Editbox13_show"),
    _by_selector("input[id*='To']"),
    _by_selector("input[name*='To']"),
    _by_selector("input[name*='to']"),
    _by_selector("input[id*='Destination']"),
    _by_selector("input[name*='Destination']"),
    _by_selector("input[data-testid='destination-input']"),
    _by_selector("input[placeholder*='To']"),
    _by_selector("input[placeholder*='to']"),
    _by_placeholder(re.compile("destination", re.I)),
    _by_placeholder(re.compile("to", re.I)),
    _by_label(re.compile("to", re.I)),
)

DATE_LOCATORS: Sequence[LocatorFactory] = (
    _by_selector("input[name='txtDate']"),
    _by_selector("input[name='JourneyDate']"),
    _by_selector("#txtDate"),
    _by_selector("input[type='date']"),
    _by_placeholder(re.compile("date", re.I)),
)

SEARCH_BUTTON_LOCATORS: Sequence[LocatorFactory] = (
    _by_selector("#btnSearch"),
    _by_selector("button:has-text('Search Flight')"),
    _by_selector("button:has-text('Search Flights')"),
    _by_selector("button:has-text('Search')"),
    _by_role(re.compile("search", re.I)),
)

RESULT_ROW_SELECTORS: Sequence[str] = (
    "div:has(button:has-text('Book'))",  # Any div with a "Book" button (visible in screenshot)
    "div:has-text('Flight Info')",  # Divs containing "Flight Info" text
    ".flight-card",
    "#flight-results-list .flight-card",
    "[data-testid='result-row']",
    "[data-testid*='result-card']",
    ".result-row",
    ".flightCard",
    ".result-card",
    ".flight-result-card",
    "div[class*='flight']",
)

LOADER_SELECTORS: Sequence[str] = (
    ".loader",
    ".loading",
    "#loader",
    ".progress",
)

TEXT_NORMALIZER = re.compile(r"\s+")


class BudgetTicketScraper:
    """Capsulates the Playwright browser lifecycle and scraping steps."""

    def __init__(self, *, headless: bool = True) -> None:
        self.headless = headless
        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    async def __aenter__(self) -> "BudgetTicketScraper":
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        )
        # Set longer timeouts for slow networks
        self._context = await self._browser.new_context(
            viewport={"width": 1440, "height": 900},
            ignore_https_errors=True,
        )
        self._page = await self._context.new_page()
        # Set default timeout for page operations
        self._page.set_default_timeout(60000)
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def search(self, params: FlightSearchParams) -> List[FlightResult]:
        if not self._page:
            raise RuntimeError("BudgetTicketScraper must be used as an async context manager.")

        # Navigate with a more lenient wait strategy and longer timeout
        try:
            await self._page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60000)
        except PlaywrightTimeoutError:
            # If domcontentloaded times out, try with just commit
            try:
                await self._page.goto(BASE_URL, wait_until="commit", timeout=60000)
            except PlaywrightTimeoutError:
                raise FlightSearchError("Failed to load BudgetTicket website within timeout period.")
        
        # Wait for page to be interactive
        await self._page.wait_for_load_state("domcontentloaded")
        await self._page.wait_for_timeout(3000)  # Give JS time to render form elements
        
        # Try to wait for any input field to appear as a sign the form is loaded
        try:
            await self._page.wait_for_selector("input", timeout=15000)
        except PlaywrightTimeoutError:
            # If no input found, try to continue anyway - emergency fallback will handle it
            pass
        
        await self._fill_city_field("origin", ORIGIN_LOCATORS, params.origin)
        await self._fill_city_field("destination", DESTINATION_LOCATORS, params.destination)
        await self._set_journey_date(params.journey_date)
        await self._trigger_search()
        await self._wait_for_results()
        raw_results = await self._collect_results(params)

        if not raw_results:
            raise FlightSearchError("No flight results were detected on the results page.")
        return raw_results

    async def _fill_city_field(
        self,
        label: str,
        locator_factories: Sequence[LocatorFactory],
        value: str,
    ) -> None:
        """Fill city field using the most reliable method - get_by_role."""
        try:
            # Use get_by_role which is more reliable
            if label == "origin":
                field = self._page.get_by_role("textbox", name="Select Origin City")
            else:
                field = self._page.get_by_role("textbox", name="Select Destination City")
            
            await field.click()
            await field.press_sequentially(value, delay=100)
            
            # Wait for suggestion to appear (format: "CODE - CITYNAME")
            suggestion_text = value.upper()
            suggestion_locator = self._page.get_by_text(re.compile(f".* - {re.escape(suggestion_text)}", re.I))
            
            try:
                await suggestion_locator.wait_for(state="visible", timeout=5000)
                await suggestion_locator.click()
                await self._page.wait_for_timeout(500)
                return
            except PlaywrightTimeoutError:
                await field.press("Enter")
                await self._page.wait_for_timeout(1000)
                return
                
        except Exception as exc:  # noqa: BLE001
            pass  # Try fallback
        
        # Fallback: try alternative locators
        field = await self._find_locator(locator_factories, timeout=10000)
        if field:
            try:
                await field.scroll_into_view_if_needed()
                await field.click(force=True)
                await self._page.wait_for_timeout(300)
                await field.fill("")
                await field.type(value, delay=75)
                await self._page.wait_for_timeout(1000)
                try:
                    await field.press("Enter")
                    await self._page.wait_for_timeout(500)
                except PlaywrightTimeoutError:
                    pass
                return
            except Exception as exc:  # noqa: BLE001
                pass  # Continue to next fallback

        if await self._fallback_fill_city(label, value):
            await self._page.wait_for_timeout(1000)
            return

        raise FlightSearchError(f"Unable to locate the {label} input on BudgetTicket.")

    async def _set_journey_date(self, travel_date: date) -> None:
        """Set the journey date field."""
        formatted_iso = travel_date.isoformat()
        alt_format = travel_date.strftime("%d-%b-%Y")
        
        # Try multiple date field selectors
        date_selectors = [
            "input[placeholder*='Departure']",
            "input[placeholder*='Date']",
            "input[name='txtDate']",
            "input[type='date']",
        ]
        
        for selector in date_selectors:
            try:
                field = self._page.locator(selector).first
                if await field.count() > 0 and await field.is_visible():
                    await field.click()
                    await self._page.wait_for_timeout(300)
                    await field.fill("")
                    
                    # Try ISO format first, then fallback format
                    try:
                        await field.fill(formatted_iso)
                        await self._page.wait_for_timeout(500)
                        if await field.input_value():
                            return
                    except Exception:  # noqa: BLE001
                        pass
                    
                    try:
                        await field.fill(alt_format)
                        await self._page.wait_for_timeout(500)
                        return
                    except Exception:  # noqa: BLE001
                        pass
            except Exception:  # noqa: BLE001
                continue
        
        # JavaScript fallback
        try:
            updated = await self._page.evaluate(
                """(args) => {
                    const candidates = Array.from(document.querySelectorAll("input"))
                        .filter(el => {
                            const placeholder = (el.placeholder || "").toLowerCase();
                            const name = (el.name || "").toLowerCase();
                            return placeholder.includes("date") || placeholder.includes("departure") || 
                                   name.includes("date") || el.type === "date";
                        });
                    if (candidates.length === 0) return false;
                    const candidate = candidates[0];
                    candidate.focus();
                    candidate.click();
                    candidate.value = args.isoDate;
                    candidate.dispatchEvent(new Event("input", { bubbles: true }));
                    candidate.dispatchEvent(new Event("change", { bubbles: true }));
                    if (candidate.value !== args.isoDate) {
                        candidate.value = args.fallback;
                        candidate.dispatchEvent(new Event("input", { bubbles: true }));
                        candidate.dispatchEvent(new Event("change", { bubbles: true }));
                    }
                    return true;
                }""",
                {"isoDate": formatted_iso, "fallback": alt_format},
            )
            if updated:
                await self._page.wait_for_timeout(500)
                return
        except Exception:  # noqa: BLE001
            pass
        
        # Continue anyway (date field may auto-set)
        await self._page.wait_for_timeout(1000)

    async def _trigger_search(self) -> None:
        """Click the search button."""
        try:
            search_button = self._page.get_by_role("button", name="Search")
            await search_button.click()
            await self._page.wait_for_timeout(1000)
            return
        except Exception as exc:  # noqa: BLE001
            pass  # Try fallback
        
        # Fallback: try alternative button locators
        last_error: Exception | None = None
        for factory in SEARCH_BUTTON_LOCATORS:
            locator = await self._find_locator((factory,))
            if locator:
                try:
                    await locator.click()
                    return
                except Exception as exc:  # noqa: BLE001
                    last_error = exc
        raise FlightSearchError("Failed to trigger the flight search.") from last_error

    async def _wait_for_results(self) -> None:
        """Wait for flight results to load."""
        try:
            await self._page.wait_for_load_state("domcontentloaded", timeout=30000)
        except PlaywrightTimeoutError:
            pass
        
        # Wait for loaders to disappear
        for selector in LOADER_SELECTORS:
            try:
                loader = self._page.locator(selector)
                count = await loader.count()
                if count > 0:
                    for i in range(count):
                        try:
                            await loader.nth(i).wait_for(state="hidden", timeout=5000)
                        except PlaywrightTimeoutError:
                            pass
            except Exception:  # noqa: BLE001
                continue

        await self._page.wait_for_timeout(3000)
        
        # Look for "Book" buttons as indicator of results
        try:
            book_button = self._page.get_by_role("button", name="Book")
            await book_button.first.wait_for(state="visible", timeout=10000)
            return
        except PlaywrightTimeoutError:
            pass
        
        # Try alternative selectors
        for selector in RESULT_ROW_SELECTORS:
            try:
                await self._page.wait_for_selector(selector, timeout=5000, state="visible")
                return
            except PlaywrightTimeoutError:
                continue
        
        # Check page content as fallback
        page_text = await self._page.content()
        if ("book" in page_text.lower() and "price" in page_text.lower()) or "flight info" in page_text.lower():
            return
        
        raise FlightSearchError("Flight results did not finish loading in time.")

    async def _collect_results(self, params: FlightSearchParams) -> List[FlightResult]:
        cards = await self._locate_result_cards()
        timestamp = datetime.now(timezone.utc).isoformat()
        results: List[FlightResult] = []

        for card in cards:
            airline = await self._extract_text(
                card,
                [
                    "[data-testid='airline-name']",
                    ".airline-name",
                    ".airLineName",
                    ".airline",
                ],
            )
            flight_number = await self._extract_text(
                card,
                [
                    "[data-testid='flight-number']",
                    ".flight-number",
                    ".flt-no",
                    ".flightNo",
                ],
            )
            departure = await self._extract_text(
                card,
                [
                    "[data-testid='departure-time']",
                    ".dept-time",
                    ".depart-time",
                    ".departure-time",
                ],
            )
            arrival = await self._extract_text(
                card,
                [
                    "[data-testid='arrival-time']",
                    ".arrv-time",
                    ".arrival-time",
                    ".arrival",
                ],
            )
            price = await self._extract_text(
                card,
                [
                    ".flight-price",  # From working code
                    "[data-testid='final-price']",
                    ".final-price",
                    ".price",
                    ".fare",
                ],
            )

            text_blob = await card.inner_text()

            results.append(
                FlightResult(
                    airline=airline or _first_match(text_blob, r"[A-Za-z ]+"),
                    flight_number=flight_number or _first_match(text_blob, r"[A-Z]{1,2}-?\d{2,4}"),
                    departure=departure or _first_match(text_blob, r"\d{1,2}:\d{2}\s?(?:AM|PM)?"),
                    arrival=arrival or _second_match(text_blob, r"\d{1,2}:\d{2}\s?(?:AM|PM)?"),
                    price=price or _first_match(text_blob, r"[\u20B9\$]\s?\d[\d,]+"),
                    origin=params.origin,
                    destination=params.destination,
                    searchdatetime=timestamp,
                )
            )
        return results

    async def _locate_result_cards(self) -> List[Locator]:
        """Locate all flight result cards on the page."""
        # Try to find cards with "Book" buttons (most reliable)
        try:
            book_buttons = self._page.get_by_role("button", name="Book")
            count = await book_buttons.count()
            if count > 0:
                cards = []
                for i in range(count):
                    button = book_buttons.nth(i)
                    card = button.locator("xpath=ancestor::div[contains(@class, '') or contains(., 'Flight Info')]").first
                    cards.append(card)
                if cards:
                    return cards
        except Exception:  # noqa: BLE001
            pass
        
        # Try standard selectors
        for context in self._search_contexts():
            for selector in RESULT_ROW_SELECTORS:
                locator = context.locator(selector)
                count = await locator.count()
                if count:
                    return [locator.nth(i) for i in range(count)]
        
        # Try text pattern matching
        for context in self._search_contexts():
            grid = context.locator("div").filter(has_text=re.compile("Non.?Stop|Stops|Duration|Flight Info", re.I))
            count = await grid.count()
            if count:
                return [grid.nth(i) for i in range(count)]
        
        return []

    async def _extract_text(self, parent: Locator, selectors: Iterable[str]) -> str:
        for selector in selectors:
            locator = parent.locator(selector)
            if await locator.count():
                text = (await locator.first.inner_text()).strip()
                if text:
                    return TEXT_NORMALIZER.sub(" ", text)
        return ""

    def _search_contexts(self) -> Sequence[PageContext]:
        if not self._page:
            return []
        contexts: List[PageContext] = [self._page]
        seen_ids = {id(self._page)}
        for frame in self._page.frames:
            frame_id = id(frame)
            if frame_id not in seen_ids:
                contexts.append(frame)
                seen_ids.add(frame_id)
        return contexts

    async def _find_locator(self, locator_factories: Sequence[LocatorFactory], timeout: int = 5000) -> Locator | None:
        for context in self._search_contexts():
            for factory in locator_factories:
                try:
                    locator = factory(context)
                except Exception:  # noqa: BLE001
                    continue
                try:
                    count = await locator.count()
                    if count > 0:
                        # If multiple matches, try to find the right one by checking placeholder
                        if count > 1:
                            # Check each match to find the visible one with correct placeholder
                            for i in range(count):
                                try:
                                    candidate = locator.nth(i)
                                    is_visible = await candidate.is_visible()
                                    if is_visible:
                                        # Verify placeholder matches our expectation
                                        placeholder = await candidate.get_attribute("placeholder") or ""
                                        if placeholder:  # If it has a placeholder, it's likely the right one
                                            return candidate
                                        # If no placeholder check needed, return first visible
                                        return candidate
                                except Exception:  # noqa: BLE001
                                    continue
                        
                        # Wait for the element to be visible/attached
                        try:
                            await locator.first.wait_for(state="attached", timeout=timeout)
                        except PlaywrightTimeoutError:
                            # Element exists but wait failed, try anyway
                            pass
                        # Verify it's visible
                        try:
                            is_visible = await locator.first.is_visible()
                            if is_visible:
                                return locator.first
                        except Exception:  # noqa: BLE001
                            # If visibility check fails, return it anyway
                            return locator.first
                except PlaywrightTimeoutError:
                    continue
                except Exception:  # noqa: BLE001
                    continue
        return None

    async def _fallback_fill_city(self, label: str, value: str) -> bool:
        """Fallback method using Playwright locators directly."""
        if label == "origin":
            # Try multiple selectors for origin
            selectors = [
                "input[placeholder*='Origin']",
                "input[placeholder*='origin']",
                "input[placeholder*='Select Origin']",
                "input#anguScroll_value[placeholder*='Origin']",
            ]
        else:
            # Try multiple selectors for destination
            selectors = [
                "input[placeholder*='Destination']",
                "input[placeholder*='destination']",
                "input[placeholder*='Select Destination']",
                "input#anguScroll_value[placeholder*='Destination']",
            ]
        
        for context in self._search_contexts():
            for selector in selectors:
                try:
                    locator = context.locator(selector).first
                    count = await locator.count()
                    if count > 0:
                        is_visible = await locator.is_visible()
                        if is_visible:
                            await locator.click()
                            await self._page.wait_for_timeout(300)
                            await locator.fill("")
                            await locator.type(value, delay=75)
                            await self._page.wait_for_timeout(1000)
                            try:
                                await locator.press("Enter")
                            except PlaywrightTimeoutError:
                                pass
                            return True
                except Exception:  # noqa: BLE001
                    continue
        return False


async def run_flight_search(
    params: FlightSearchParams,
    *,
    headless: bool = True,
    persist: bool = True,
    log_summary: bool = True,
) -> List[dict]:
    async with BudgetTicketScraper(headless=headless) as scraper:
        results = await scraper.search(params)

    payload = [result.to_dict() for result in results]
    if persist:
        write_results(payload)
    if log_summary:
        print(f"Total Flights Extracted: {len(payload)}")
    return payload


def write_results(payload: Sequence[dict], destination: Path = RESULTS_FILE) -> Path:
    destination.write_text(json.dumps(list(payload), indent=2, ensure_ascii=False))
    return destination


def _first_match(text: str, pattern: str) -> str:
    match = re.search(pattern, text)
    return match.group(0).strip() if match else ""


def _second_match(text: str, pattern: str) -> str:
    matches = re.findall(pattern, text)
    return matches[1].strip() if len(matches) >= 2 else ""


def _parse_args() -> tuple[FlightSearchParams, bool]:
    parser = argparse.ArgumentParser(description="Run BudgetTicket flight scraping.")
    parser.add_argument("--origin", default="Bangalore", help="Origin city name.")
    parser.add_argument("--destination", default="Delhi", help="Destination city name.")
    parser.add_argument(
        "--journey-date",
        default=(date.today() + timedelta(days=7)).isoformat(),
        help="Journey date in YYYY-MM-DD format.",
    )
    parser.add_argument("--headed", action="store_true", help="Run browser with a visible UI.")
    args = parser.parse_args()
    params = FlightSearchParams.create(args.origin, args.destination, args.journey_date)
    return params, not args.headed


async def _main() -> None:
    params, headless = _parse_args()
    await run_flight_search(params, headless=headless, persist=True, log_summary=True)


if __name__ == "__main__":
    asyncio.run(_main())
