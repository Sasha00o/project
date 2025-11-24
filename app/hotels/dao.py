from app.dao.base import BaseDAO
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms
from app.database import async_session_maker
from sqlalchemy import delete, or_, select


class HotelDAO(BaseDAO):
    model = Hotels

    @classmethod
    async def del_hotel(cls, hotel_id: int):

        async with async_session_maker() as session:
            del_rooms_query = delete(Rooms).where(Rooms.hotel_id == hotel_id)
            await session.execute(del_rooms_query)
            del_hotel_query = delete(cls.model).where(cls.model.id == hotel_id)
            await session.execute(del_hotel_query)
            await session.commit()

    @classmethod
    async def find_hotels(cls, search=None):
        async with async_session_maker() as session:
            query = select(cls.model)
            if search:
                query = query.where(
                    or_(
                        cls.model.name.ilike(f"%{search}%"),
                        cls.model.location.ilike(f"%{search}%")
                    )
                )
            result = await session.execute(query)
            return result.scalars().all()
