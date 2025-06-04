from fastapi import APIRouter
from app.bookings.dao import BookingDAO

router = APIRouter(
    prefix='/bookings',
    tags=["Бронирования"],
)


@router.get('')
async def get_bookings():
    result = await BookingDAO.find_one_or_none(room_id=1)
    return result
