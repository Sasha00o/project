from fastapi import APIRouter, Query, Path, HTTPException
from app.hotels.dao import HotelDAO
from app.hotels.models import Hotels
from app.hotels.rooms.dao import RoomDAO
from app.bookings.models import Bookings
from app.hotels.rooms.models import Rooms
from app.database import async_session_maker
from datetime import date
from sqlalchemy import select, and_, or_, func

router = APIRouter(prefix="/hotels", tags=['Отели'])


@router.get('')
async def get_hotels(
        search: str | None = Query(None)):
    hotels = await HotelDAO.find_hotels(search=search)
    return hotels


@router.get('/search', summary='Поиск отелей с количеством свободных комнат')
async def search_hotels_with_available_rooms(
    search: str | None = Query(
        None, description="Поиск по названию или месту"),
    date_from: date = Query(..., description="Дата заезда"),
    date_to: date = Query(..., description="Дата выезда")
):
    """
    Поиск отелей по названию или месту с указанием количества свободных комнат на указанные даты.
    Возвращает список отелей с полем available_rooms - количество свободных комнат.
    """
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
    return hotels


async def get_rooms_left(room_id: int, date_from: date, date_to: date) -> int:
    async with async_session_maker() as session:
        query = select(func.count(Bookings.id)).where(
            and_(
                Bookings.room_id == room_id,
                or_(
                    and_(Bookings.date_from >= date_from,
                         Bookings.date_from < date_to),
                    and_(Bookings.date_from <= date_from,
                         Bookings.date_to > date_from)
                )
            )
        )
        result = await session.execute(query)
        booked = result.scalar() or 0
        query_total = select(Rooms.quantity).where(Rooms.id == room_id)
        result_total = await session.execute(query_total)
        total = result_total.scalar() or 0
        return max(total - booked, 0)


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
