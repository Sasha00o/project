from sqlalchemy import delete, select, update

from app.dao.base import BaseDAO
from app.database import async_session_maker
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms


class RoomDAO(BaseDAO):
    model = Rooms

    @classmethod
    async def add_room(cls, **data):
        hotel_id = data['hotel_id']
        await cls.add(**data)
        qty = data.get('quantity', 1)
        async with async_session_maker() as session:
            query = update(Hotels).where(Hotels.id == hotel_id).values(
                rooms_quantity=Hotels.rooms_quantity + qty)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def del_room(cls, room_id: int):
        async with async_session_maker() as session:
            query1 = select(Rooms.hotel_id).where(Rooms.id == room_id)
            result1 = await session.execute(query1)
            hotel_id = result1.scalar()
            query2 = select(Hotels.rooms_quantity).where(Hotels.id == hotel_id)
            result2 = await session.execute(query2)
            qty = result2.scalar()
            query3 = delete(cls.model).where(cls.model.id == room_id)
            await session.execute(query3)
            query4 = update(Hotels).where(Hotels.id == hotel_id).values(
                rooms_quantity=Hotels.rooms_quantity - qty)
            await session.execute(query4)
            await session.commit()

    @classmethod
    async def get_rooms(cls, hotel_id):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.hotel_id == hotel_id)
            result = await session.execute(query)
            return result.scalars().all()
