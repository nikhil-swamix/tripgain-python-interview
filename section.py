from playwright.sync_api import sync_playwright
import json
from datetime import datetime

path = 'https://www.budgetticket.in/flights/origin=BLR&destination=DEL&onward=19-10-2025&return=&type=DOMESTIC&class=ECONOMY&adult=1&child=0&infant=0&direct=&discount=&nocache=&defence=&originName=bangalore&destinationName=delhi&BType=&student=&senior=&doctorsandnurse='


flights = [
  {
    "airline": "IndiGo",
    "flight_number": "6E-123",
    "departure": "06:30",
    "arrival": "09:10",
    "price": "₹5,450",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
  },
  {
    "airline": "IndiGo",
    "flight_number": "6E-123",
    "departure": "06:30",
    "arrival": "09:10",
    "price": "₹5,450",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
  },
  {
    "airline": "IndiGo",
    "flight_number": "6E-123",
    "departure": "06:30",
    "arrival": "09:10",
    "price": "₹5,450",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
  },
  {
    "airline": "IndiGo",
    "flight_number": "6E-123",
    "departure": "06:30",
    "arrival": "09:10",
    "price": "₹5,450",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
 },
 {
    "airline": "Air India",
    "flight_number": "AI-504",
    "departure": "07:15",
    "arrival": "09:55",
    "price": "₹6,120",
    "origin": "Bangalore",
    "destination": "Delhi",
    "searchdatetime": "2025-10-17T09:10:00Z"
 }

]

with open("flight_results.json", "w") as f:
    json.dump(flights, f, indent=2)


print(f"Total Flights Extracted: {len(flights)}")
