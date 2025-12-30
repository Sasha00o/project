from unittest.mock import patch

import pytest
from fastapi import HTTPException
from httpx import AsyncClient

from app.bookings.dao import BookingDAO


@pytest.mark.parametrize('room_id,date_from,date_to,booked_rooms,status_code', [
    (4, '2030-05-30', '2030-06-08', 3, 200),
    (4, '2030-05-30', '2030-06-08', 4, 200),
    (4, '2030-05-30', '2030-06-08', 5, 200),
    (4, '2030-05-30', '2030-06-08', 6, 200),
    (4, '2030-05-30', '2030-06-08', 7, 200),
    (4, '2030-05-30', '2030-06-08', 8, 200),
    (4, '2030-05-30', '2030-06-08', 9, 200),
    (4, '2030-05-30', '2030-06-08', 10, 200),


    (4, '2030-05-30', '2030-06-08', 10, 409),
    (4, '2030-05-30', '2030-06-08', 10, 409)
])
@patch('app.bookings.router.sent_booking_confirmation_email.delay')
async def test_add_and_get_booking(mock_email, room_id, date_from, date_to, booked_rooms, status_code, authenticated_ac: AsyncClient):
    # Мокируем Celery задачу, чтобы не требовался Redis
    mock_email.return_value = None

    response = await authenticated_ac.post('/bookings/add_booking', params={
        'room_id': room_id,
        'date_from': date_from,
        'date_to': date_to
    })

    assert response.status_code == status_code

    response = await authenticated_ac.get('/bookings')

    assert len(response.json()) == booked_rooms


async def test_get_bookings_and_delete_bookings(authenticated_ac: AsyncClient):
    response = await authenticated_ac.get('/bookings')
    data = response.json()
    assert isinstance(data, list)
    for booking in data:
        await BookingDAO.delete_where(id=booking['id'])

    response = await authenticated_ac.get('/bookings')

    assert len(response.json()) == 0
