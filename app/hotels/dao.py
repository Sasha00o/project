from app.dao.base import BaseDAO
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms
from app.bookings.models import Bookings
from app.database import async_session_maker
from sqlalchemy import delete, or_, select, and_, func
from datetime import date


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

    @classmethod
    async def find_hotels_with_available_rooms(cls, search: str | None, date_from: date, date_to: date):
        """
        Находит отели по названию или месту и возвращает их с количеством свободных комнат на указанные даты
        """
        async with async_session_maker() as session:
            # Базовый запрос для поиска отелей
            hotels_query = select(cls.model)
            if search:
                hotels_query = hotels_query.where(
                    or_(
                        cls.model.name.ilike(f"%{search}%"),
                        cls.model.location.ilike(f"%{search}%")
                    )
                )
            
            hotels_result = await session.execute(hotels_query)
            hotels = hotels_result.scalars().all()
            
            result = []
            for hotel in hotels:
                # Находим все комнаты отеля
                rooms_query = select(Rooms).where(Rooms.hotel_id == hotel.id)
                rooms_result = await session.execute(rooms_query)
                rooms = rooms_result.scalars().all()
                
                total_available_rooms = 0
                
                # Для каждой комнаты считаем свободные на указанные даты
                for room in rooms:
                    # Считаем забронированные комнаты на указанные даты
                    booked_query = select(func.count(Bookings.id)).where(
                        and_(
                            Bookings.room_id == room.id,
                            or_(
                                and_(
                                    Bookings.date_from >= date_from,
                                    Bookings.date_from < date_to
                                ),
                                and_(
                                    Bookings.date_from <= date_from,
                                    Bookings.date_to > date_from
                                )
                            )
                        )
                    )
                    booked_result = await session.execute(booked_query)
                    booked_count = booked_result.scalar() or 0
                    
                    # Считаем свободные комнаты (не может быть меньше 0)
                    available = max(room.quantity - booked_count, 0)
                    total_available_rooms += available
                
                # Добавляем отель с количеством свободных комнат
                result.append({
                    "id": hotel.id,
                    "name": hotel.name,
                    "location": hotel.location,
                    "services": hotel.services,
                    "rooms_quantity": hotel.rooms_quantity,
                    "image_id": hotel.image_id,
                    "available_rooms": total_available_rooms
                })
            
            return result
