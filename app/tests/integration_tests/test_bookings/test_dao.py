from datetime import datetime

import pytest

from app.bookings.dao import BookingDAO


async def test_add_and_get_booking():
    new_booking = await BookingDAO.add_booking(
        user_id=2,
        room_id=2,
        date_from=datetime.strptime("2023-07-05", '%Y-%m-%d'),
        date_to=datetime.strptime('2025-07-25', '%Y-%m-%d')
    )

    new_booking = await BookingDAO.find_by_id(new_booking.id)

    assert new_booking is not None

    await BookingDAO.delete_where(id=new_booking.id)

    new_booking = await BookingDAO.find_by_id(new_booking.id)

    assert new_booking is None
