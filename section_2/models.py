
from pydantic import BaseModel


class FlightSearchResponse(BaseModel):
    searchdatetime: str
    origin: str
    destination: str
    journey_date: str
    flights: list
    total_flights: int

class FlightSearchRequest(BaseModel):
    origin: str
    destination: str
    journey_date: str
