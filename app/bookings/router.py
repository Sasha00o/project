from datetime import date
from fastapi import APIRouter, Depends, Request
from app.bookings.dao import BookingDAO
from app.bookings.shemas import SBooking
from app.users.dependencies import get_current_user
from app.users.models import Users
from app.exceptions import RoomCannotBeBooked
from fastapi import HTTPException

router = APIRouter(
    prefix='/bookings',
    tags=["Бронирования"],
)


@router.get('')
async def get_bookings(user: Users = Depends(get_current_user)) -> list[SBooking]:
    return await BookingDAO.find_all(user_id=user.id)


@router.post('/add_booking')
async def add_booking(
    room_id: int, date_from: date, date_to: date,
    user: Users = Depends(get_current_user)
):
    booking = await BookingDAO.add_booking(user.id, room_id, date_from, date_to)
    if not booking:
        raise RoomCannotBeBooked
    return await BookingDAO.add_booking(user.id, room_id, date_from, date_to)


@router.delete('/{booking_id}', status_code=204, summary='Удаление бронирования пользователя')
async def delete_booking(
    booking_id: int,
    user: Users = Depends(get_current_user)
):
    booking = await BookingDAO.find_one_or_none(id=booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail='Booking not found')
    if booking.user_id != user.id:
        raise HTTPException(
            status_code=403, detail='Forbidden: cannot delete this booking')
    await BookingDAO.delete_where(id=booking_id)
    return None
