import asyncio
from datetime import date, datetime
import json
import pytest_asyncio
import pytest
from sqlalchemy import insert
from app.database import Base, async_session_maker, engine
from app.config import settings
from app.main import app as fastapi_app

from app.bookings.models import Bookings
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms
from app.users.models import Users

from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport


from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend

FastAPICache.init(InMemoryBackend(), prefix="fastapi-cache")


@pytest_asyncio.fixture(scope='session', autouse=True)
async def prepare_database():
    assert settings.MODE == 'TEST'

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    def open_mock_json(model: str):
        with open(f"app/tests/mock_{model}.json", encoding='utf-8') as file:
            return json.load(file)

    hotels = open_mock_json('hotels')
    rooms = open_mock_json('rooms')
    users = open_mock_json('users')
    bookings = open_mock_json('bookings')

    for booking in bookings:
        booking['date_from'] = date.fromisoformat(booking['date_from'])
        booking['date_to'] = date.fromisoformat(booking['date_to'])
    async with async_session_maker() as session:
        add_hotels = insert(Hotels).values(hotels)
        add_rooms = insert(Rooms).values(rooms)
        add_users = insert(Users).values(users)
        add_bookings = insert(Bookings).values(bookings)

        await session.execute(add_hotels)
        await session.execute(add_rooms)
        await session.execute(add_users)
        await session.execute(add_bookings)

        await session.commit()


@pytest.fixture(scope='session')
def event_loop(request):
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


fastapi_transport = ASGITransport(app=fastapi_app)


@pytest.fixture(scope='function')
async def ac():
    async with AsyncClient(transport=fastapi_transport, base_url='http://test',) as ac:
        yield ac


@pytest.fixture(scope='function')
async def session():
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture(scope='function')
async def authenticated_ac():
    async with AsyncClient(transport=fastapi_transport, base_url='http://test',) as ac:
        response = await ac.post('/auth/login', json={
            'email': 'test@test.com',
            'password': 'test'
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        yield ac
