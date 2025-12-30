from sqlalchemy import delete, insert, select, update

from app.database import async_session_maker


class ModelNone:
    pass


class BaseDAO:
    model = ModelNone

    @classmethod
    async def find_by_id(cls, model_id):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(id=model_id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def find_one_or_none(cls, **filter_by):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def find_all(cls, **filer_by):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filer_by)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def add(cls, **data):
        async with async_session_maker() as session:
            query = insert(cls.model).values(**data)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def delete_where(cls, **filters):
        async with async_session_maker() as session:
            query = delete(cls.model).filter_by(**filters)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def update_by_id(cls, id, **data):
        if cls.model is None:
            raise NotImplementedError()
        if not data:
            raise ValueError()
        async with async_session_maker() as session:
            query = (update(cls.model).where(cls.model.id == id).values(
                **data).execution_options(synchronize_session="fetch"))
            await session.execute(query)
            await session.commit()
