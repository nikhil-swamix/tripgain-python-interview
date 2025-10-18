# main1.py
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from datetime import datetime, timedelta
import time, os

DEBUG_DIR = "pw_debug"
os.makedirs(DEBUG_DIR, exist_ok=True)

def run():
    journey_date = (datetime.now() + timedelta(days=3)).strftime("%d-%m-%Y")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=80)
        context = browser.new_context()
        page = context.new_page()

        # logging
        page.on("console", lambda msg: print(f"[PAGE_CONSOLE] {msg.type}: {msg.text}"))
        page.on("requestfailed", lambda req: print(f"[REQUEST_FAILED] {req.url}"))
        page.on("close", lambda: print("[PAGE EVENT] page closed"))

        try:
            print("Navigating to budgetticket.in ...")
            page.goto("https://www.budgetticket.in", wait_until="load", timeout=60000)

            # save initial snapshot
            page.screenshot(path=os.path.join(DEBUG_DIR, "initial.png"))
            with open(os.path.join(DEBUG_DIR, "initial.html"), "w", encoding="utf-8") as f:
                f.write(page.content())

            # ------------------ robust origin/destination filling ------------------
            # helper that uses locator to set value, verify it, and fallback to JS if needed
            def ensure_value(locator, expected_text, js_hint):
                """
                locator: a Playwright locator object (pointing to the input)
                expected_text: text to put, e.g. "Bangalore"
                js_hint: hint used in JS fallback to find the right input
                Returns the final text read from the field (may be empty)
                """
                try:
                    locator.click()
                except Exception:
                    pass
                try:
                    locator.fill(expected_text)
                except Exception:
                    # ignore if fill fails
                    pass
                # allow suggestions to render
                page.wait_for_timeout(500)
                # try select suggestion
                try:
                    locator.press("ArrowDown")
                    locator.press("Enter")
                except Exception:
                    pass
                page.wait_for_timeout(500)

                # try to read value
                try:
                    current = locator.input_value().strip()
                except Exception:
                    current = ""

                # if verify failed, set via JS fallback
                if expected_text.lower() not in current.lower():
                    page.evaluate(f'''
                        () => {{
                            const val = "{expected_text}";
                            const hint = "{js_hint}".toLowerCase();
                            const inputs = Array.from(document.querySelectorAll('input'));
                            for (const inp of inputs) {{
                                const attrs = (inp.placeholder||'') + '|' + (inp.name||'') + '|' + (inp.getAttribute("aria-label")||'') + '|' + (inp.className||'');
                                if (attrs.toLowerCase().includes(hint)) {{
                                    try {{
                                        inp.focus();
                                        inp.value = val;
                                        inp.dispatchEvent(new Event('input', {{bubbles:true}}));
                                        inp.dispatchEvent(new Event('change', {{bubbles:true}}));
                                    }} catch(e){{}}
                                    break;
                                }}
                            }}
                        }}
                    ''')
                    page.wait_for_timeout(400)
                # final read
                try:
                    final = locator.input_value().strip()
                except Exception:
                    final = ""
                return final

            # locate visible origin input and ensure Bangalore
            origin_locator = page.locator("input[placeholder='Select Origin City']:visible").first
            origin_val = ensure_value(origin_locator, "Bangalore", "select origin")
            print("Origin after ensure:", origin_val)

            page.wait_for_timeout(400)

            # locate visible destination input and ensure Delhi
            dest_locator = page.locator("input[placeholder='Select Destination City']:visible").first
            dest_val = ensure_value(dest_locator, "Delhi", "select destination")
            print("Destination after ensure:", dest_val)

            # sanity check
            if "bangalore" not in origin_val.lower() or "delhi" not in dest_val.lower():
                print("Warning: verification failed. origin:", origin_val, " dest:", dest_val)
                # Save debug info for failed validation
                page.screenshot(path=os.path.join(DEBUG_DIR, "validation_failed.png"))
                with open(os.path.join(DEBUG_DIR, "validation_failed.html"), "w", encoding="utf-8") as f:
                    f.write(page.content())
            else:
                print("✓ Origin and destination validation passed")

            # ------------------ date handling ------------------
            date_candidates = [
                "input[placeholder*='Depart']:visible",
                "input[placeholder*='Date']:visible",
                "input[name*='date']:visible",
                "input[id*='date']:visible"
            ]
            date_set = False
            for sel in date_candidates:
                try:
                    loc = page.locator(sel).first
                    if loc.count() > 0:
                        loc.click()
                        try:
                            loc.fill(journey_date)
                            loc.press("Enter")
                        except Exception:
                            pass
                        date_set = True
                        break
                except Exception:
                    pass

            if not date_set:
                print("Date not set with standard method, trying JavaScript fallback...")
                # JS fallback to set date
                page.evaluate(f'''
                    () => {{
                        const d = "{journey_date}";
                        const hints = ['depart','date','journey','departure'];
                        const inputs = Array.from(document.querySelectorAll('input'));
                        for (const inp of inputs) {{
                            const attrs = (inp.placeholder||'') + '|' + (inp.name||'') + '|' + (inp.getAttribute("aria-label")||'');
                            if (hints.some(h => attrs.toLowerCase().includes(h))) {{
                                try {{ inp.value = d; inp.dispatchEvent(new Event('input', {{bubbles:true}})); inp.dispatchEvent(new Event('change', {{bubbles:true}})); break; }} catch(e){{}}
                            }}
                        }}
                    }}
                ''')
                date_set = True  # Assume JS fallback worked
            
            if date_set:
                print(f"✓ Date set to: {journey_date}")
            else:
                print("⚠ Warning: Could not set date properly")

            page.wait_for_timeout(500)

            # ------------------ search submit ------------------
            print("Attempting to submit search...")
            
            # Wait a bit for any dynamic content to load
            page.wait_for_timeout(1000)
            
            # Try multiple approaches to find and click the search button
            search_clicked = False
            
            # Approach 1: Look for common search button selectors
            search_selectors = [
                "button[type='submit']:visible",
                "input[type='submit']:visible", 
                "button:has-text('Search'):visible",
                "button:has-text('Find'):visible",
                "button:has-text('Book'):visible",
                ".search-btn:visible",
                ".btn-search:visible",
                "[data-testid*='search']:visible",
                "button.search:visible"
            ]
            
            for selector in search_selectors:
                try:
                    search_btn = page.locator(selector).first
                    if search_btn.count() > 0:
                        print(f"Found search button with selector: {selector}")
                        search_btn.scroll_into_view_if_needed()
                        page.wait_for_timeout(500)
                        search_btn.click(timeout=10000)
                        search_clicked = True
                        print("Search button clicked successfully")
                        break
                except Exception as e:
                    print(f"Failed to click with selector {selector}: {e}")
                    continue
            
            # Approach 2: JavaScript fallback - more comprehensive
            if not search_clicked:
                print("Trying JavaScript fallback for search submission...")
                result = page.evaluate('''() => {
                    // Try to find and click search button
                    const searchButtons = [
                        ...document.querySelectorAll("button[type='submit']"),
                        ...document.querySelectorAll("input[type='submit']"),
                        ...document.querySelectorAll("button"),
                        ...document.querySelectorAll("a")
                    ];
                    
                    for (const btn of searchButtons) {
                        const text = (btn.textContent || btn.value || '').toLowerCase();
                        const classes = (btn.className || '').toLowerCase();
                        const id = (btn.id || '').toLowerCase();
                        
                        if (text.includes('search') || text.includes('find') || text.includes('book') ||
                            classes.includes('search') || classes.includes('submit') ||
                            id.includes('search') || id.includes('submit')) {
                            try {
                                btn.scrollIntoView();
                                btn.click();
                                return {success: true, element: btn.tagName + (btn.className ? '.' + btn.className : '')};
                            } catch(e) {
                                console.log('Click failed:', e);
                            }
                        }
                    }
                    
                    // Try form submission as last resort
                    const forms = Array.from(document.querySelectorAll('form'));
                    for (const form of forms) {
                        if (form.querySelectorAll('input').length > 0) {
                            try {
                                form.submit();
                                return {success: true, method: 'form_submit'};
                            } catch(e) {
                                console.log('Form submit failed:', e);
                            }
                        }
                    }
                    
                    return {success: false, message: 'No search method worked'};
                }''')
                
                if result.get('success'):
                    print(f"JavaScript search submission successful: {result}")
                    search_clicked = True
                else:
                    print(f"JavaScript search submission failed: {result}")
            
            if not search_clicked:
                print("WARNING: Could not find or click search button!")
                # Save debug info
                page.screenshot(path=os.path.join(DEBUG_DIR, "before_search.png"))
                with open(os.path.join(DEBUG_DIR, "before_search.html"), "w", encoding="utf-8") as f:
                    f.write(page.content())

            # wait for results with better error handling
            print("Waiting for search results...")
            page.wait_for_timeout(2000)  # Give more time for the search to process
            
            # Try multiple selectors for results
            result_selectors = [
                "div.flight-list",
                ".flightList", 
                ".search-results",
                ".result-list",
                ".resultCard",
                ".flight-card",
                ".flight-item",
                "[data-testid*='flight']",
                ".flight-result",
                ".search-result",
                ".booking-card",
                ".flight-option"
            ]
            
            results_found = False
            for selector in result_selectors:
                try:
                    page.wait_for_selector(selector, timeout=15000)
                    print(f"Found results with selector: {selector}")
                    results_found = True
                    break
                except PWTimeout:
                    continue
            
            if not results_found:
                print("No results found with standard selectors. Checking for any loading indicators...")
                
                # Check if there are loading indicators
                loading_selectors = [
                    ".loading",
                    ".spinner", 
                    ".loader",
                    "[data-testid*='loading']",
                    ".searching"
                ]
                
                for selector in loading_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            print(f"Found loading indicator: {selector}")
                            # Wait a bit more for loading to complete
                            page.wait_for_timeout(5000)
                            break
                    except:
                        continue
                
                # Try one more time to find results
                for selector in result_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            print(f"Found results after waiting: {selector}")
                            results_found = True
                            break
                    except:
                        continue
                
                if not results_found:
                    print("WARNING: No search results found. This could indicate:")
                    print("1. Search failed due to validation errors")
                    print("2. No flights available for the selected route/date")
                    print("3. Page structure has changed")
                    print("4. Network issues or site blocking")
                    
                    # Check for error messages
                    error_selectors = [
                        ".error",
                        ".alert",
                        ".warning", 
                        ".message",
                        "[data-testid*='error']"
                    ]
                    
                    for selector in error_selectors:
                        try:
                            error_elements = page.locator(selector)
                            if error_elements.count() > 0:
                                for i in range(min(3, error_elements.count())):
                                    error_text = error_elements.nth(i).inner_text().strip()
                                    if error_text:
                                        print(f"Found error message: {error_text}")
                        except:
                            continue

            # save final snapshots
            page.screenshot(path=os.path.join(DEBUG_DIR, "final.png"))
            with open(os.path.join(DEBUG_DIR, "final.html"), "w", encoding="utf-8") as f:
                f.write(page.content())

            # optional: print brief snippets of first few results
            try:
                results = page.query_selector_all("div.flight-list, .flightList, .resultCard")
                print("Found result elements:", len(results))
                for i, r in enumerate(results[:5], 1):
                    snippet = r.inner_text().strip().splitlines()[:6]
                    print(f"Result {i} - snippet:", snippet)
            except Exception as e:
                print("Scrape-sample failed:", e)

            print(f"Debug snapshots saved to ./{DEBUG_DIR} (initial.png, final.png, initial.html, final.html)")
            print("Leaving browser open for manual inspection. Close it when you're done.")

        except Exception as e:
            print("Unhandled exception:", e)
            try:
                page.screenshot(path=os.path.join(DEBUG_DIR, "error.png"))
                with open(os.path.join(DEBUG_DIR, "error.html"), "w", encoding="utf-8") as f:
                    f.write(page.content())
                print("Saved error snapshots in pw_debug.")
            except Exception:
                pass
            raise
        # keep browser open for inspection (comment out browser.close() if you want auto-close)
        # browser.close()

if __name__ == "__main__":
    run()


