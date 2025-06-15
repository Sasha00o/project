from fastapi import FastAPI, Query, Depends
from app.bookings.router import router as router_bookings
from app.users.router import router as router_users
import requests
from typing import Optional
from datetime import date
from pydantic import BaseModel


app = FastAPI()

app.include_router(router_users)
app.include_router(router_bookings)


class SHotelsSearchArgs:
    def __init__(
        self,
        date_from: date,
        date_to: date,
        location: str,
        stars: Optional[int] = Query(None, ge=1, le=5),
        has_spa: Optional[bool] = None
    ):
        self.location = location
        self.date_from = date_from
        self.date_to = date_to
        self.stars = stars
        self.has_spa = has_spa


class SBooking(BaseModel):
    room_id: int
    date_to: date
    date_from: date


class SHotels(BaseModel):
    adress: str
    name: str
    stars: int


@app.get('/hotels')
def get_hotel(search_args: SHotelsSearchArgs = Depends()):

    return search_args


@app.post('/bookings')
def add_booking(booking: SBooking):
    pass
