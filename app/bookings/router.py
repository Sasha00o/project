from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi_versioning import version
from pydantic import TypeAdapter, parse_obj_as

from app.bookings.dao import BookingDAO
from app.bookings.shemas import SBooking
from app.exceptions import RoomCannotBeBooked
from app.tasks.tasks import sent_booking_confirmation_email
from app.users.dependencies import get_current_user
from app.users.models import Users

router = APIRouter(
    prefix='/bookings',
    tags=["Бронирования"],
)


@router.get('')
@version(1)
async def get_bookings(user: Users = Depends(get_current_user)) -> list[SBooking]:
    return await BookingDAO.find_all(user_id=user.id)


@router.post('/add_booking')
@version(1)
async def add_booking(
    room_id: int, date_from: date, date_to: date,
    user: Users = Depends(get_current_user)
):
    booking = await BookingDAO.add_booking(user.id, room_id, date_from, date_to)
    if not booking:
        raise RoomCannotBeBooked
    booking_dict = TypeAdapter(SBooking).validate_python(booking).model_dump()
    sent_booking_confirmation_email.delay(booking_dict, user.email)
    return booking_dict


@router.delete('/{booking_id}', status_code=204, summary='Удаление бронирования пользователя')
@version(1)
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
    return {'ok': True}
