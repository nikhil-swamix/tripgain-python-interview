from fastapi import FastAPI 
import flight_search 
app = FastAPI() 
@app.get("/flights/") 
def get_flights(origin: str, destination: str, journey_date: str): 
    data = flight_search.scrape_flights(origin, destination, journey_date)
     # Return parsed flight data as JSON return data