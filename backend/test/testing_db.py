import asyncio
from sqlalchemy import Column, Integer, String
from shared.database import BookRentalModelBase, create_engine, create_async_session_factory


class TestModel(BookRentalModelBase):
    __tablename__ = "test_table"

    id = Column(Integer, primary_key=True, autoincrement="auto")
    name = Column(String(40))


async def main():
    engine = create_engine("test.db")

    async with engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)

    factory = create_async_session_factory(engine)
    async with factory() as session:
        session.add(TestModel(name="Test Name"))
        await session.commit()

    async with factory() as session:
        result = await session.get(TestModel, 1)
        print(f"Got: {result.name}")

    await engine.dispose()


asyncio.run(main())
