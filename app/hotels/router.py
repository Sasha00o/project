import asyncio
from typing import List
from fastapi import APIRouter, Query, Path, HTTPException
from app.hotels.dao import HotelDAO
from datetime import date
from fastapi_cache.decorator import cache
from pydantic import parse_obj_as
from app.hotels.schemas import HotelInfo


router = APIRouter(prefix="/hotels", tags=['Отели'])


@router.get('')
async def get_hotels(
        search: str | None = Query(None)):
    hotels = await HotelDAO.find_hotels(search=search)
    return hotels


@router.get('/search', summary='Поиск отелей с количеством свободных комнат')
@cache(expire=120)
async def search_hotels_with_available_rooms(
    search: str | None = Query(
        None, description="Поиск по названию или месту"),
    date_from: date = Query(..., description="Дата заезда"),
    date_to: date = Query(..., description="Дата выезда")
):
    await asyncio.sleep(3)
    if date_from >= date_to:
        raise HTTPException(
            status_code=400,
            detail="Дата выезда должна быть позже даты заезда"
        )

    hotels = await HotelDAO.find_hotels_with_available_rooms(
        search=search,
        date_from=date_from,
        date_to=date_to
    )
    hotels_json = parse_obj_as(List[HotelInfo], hotels)
    return hotels_json


@router.get('/id/{hotel_id}', summary='Получение одного отеля по ID')
async def get_hotel_by_id(hotel_id: int):
    hotel = await HotelDAO.find_one_or_none(id=hotel_id)
    if not hotel:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail='Hotel not found')
    return {
        "id": hotel.id,
        "name": hotel.name,
        "location": hotel.location,
        "services": hotel.services,
        "rooms_quantity": hotel.rooms_quantity,
        "image_id": hotel.image_id,
    }
