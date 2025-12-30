import json
from datetime import date

from sqlalchemy import and_, case, delete, func, or_, select

from app.bookings.models import Bookings
from app.dao.base import BaseDAO
from app.database import async_session_maker
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms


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
        async with async_session_maker() as session:
            booked_rooms_subquery = (
                select(
                    Bookings.room_id,
                    func.count(Bookings.id).label('booked_count')
                )
                .where(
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
                .group_by(Bookings.room_id)
                .subquery()
            )

            available_rooms_subquery = (
                select(
                    Rooms.hotel_id,
                    func.sum(
                        case(
                            (Rooms.quantity - func.coalesce(booked_rooms_subquery.c.booked_count, 0) > 0,
                             Rooms.quantity - func.coalesce(booked_rooms_subquery.c.booked_count, 0)),
                            else_=0
                        )
                    ).label('available_rooms')
                )
                .outerjoin(
                    booked_rooms_subquery,
                    Rooms.id == booked_rooms_subquery.c.room_id
                )
                .group_by(Rooms.hotel_id)
                .subquery()
            )

            query = (
                select(
                    cls.model.id,
                    cls.model.name,
                    cls.model.location,
                    cls.model.services,
                    cls.model.rooms_quantity,
                    cls.model.image_id,
                    func.coalesce(available_rooms_subquery.c.available_rooms, 0).label(
                        'available_rooms')
                )
                .outerjoin(
                    available_rooms_subquery,
                    cls.model.id == available_rooms_subquery.c.hotel_id
                )
            )

            if search:
                query = query.where(
                    or_(
                        cls.model.name.ilike(f"%{search}%"),
                        cls.model.location.ilike(f"%{search}%")
                    )
                )

            result = await session.execute(query)
            rows = result.all()

            hotels_list = []
            for row in rows:
                services_value = row.services
                if isinstance(services_value, list):
                    services_value = {
                        service: True for service in services_value}
                elif not isinstance(services_value, dict):
                    services_value = {}

                hotel_dict = {
                    "name": row.name,
                    "location": row.location,
                    "services": services_value,
                    "rooms_quantity": row.rooms_quantity,
                    "image_id": row.image_id,
                    "available_rooms": int(row.available_rooms) if row.available_rooms else 0
                }
                hotels_list.append(hotel_dict)

            return hotels_list
