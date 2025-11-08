# Wait for at least one flight card to appear
        page.wait_for_selector("div[ng-click*='SelectFlight']")

        flights = page.query_selector_all("div[ng-click*='SelectFlight']")
        results = []

        for flight in flights:
            # Airline name from logo filename (e.g., 6E.png)
            airline_img = flight.query_selector("img.air-logo-xs")
            airline_name = None
            if airline_img:
                src = airline_img.get_attribute("src")
                if src:
                    airline_name = src.split("/")[-1].split(".")[0]

            # Flight number
            flight_number_el = flight.query_selector("span.lbl-small.lbl-bold.ng-binding.ng-scope")
            flight_number = flight_number_el.inner_text().strip() if flight_number_el else None

            # Departure and arrival times
            time_elems = flight.query_selector_all("p.lbl-huge.ng-binding")
            departure_time = time_elems[0].inner_text().strip() if len(time_elems) > 0 else None
            arrival_time = time_elems[1].inner_text().strip() if len(time_elems) > 1 else None

            # Price
            price_el = flight.query_selector("span.lbl-bold.lbl-large.text-primary.ng-binding")
            price = price_el.inner_text().strip() if price_el else None

            results.append({
                "airline_name": airline_name,
                "flight_number": flight_number,
                "departure_time": departure_time,
                "arrival_time": arrival_time,
                "price": price
            })
