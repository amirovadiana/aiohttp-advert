import os
import datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, mapped_column, MappedColumn
from sqlalchemy import Integer, String, DateTime, func


POSTGRES_USER = os.getenv('POSTGRES_USER', 'user')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', '1234')
POSTGRES_DB = os.getenv('POSTGRES_DB', 'advert')
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5431')

PG_DSN =(
    f'postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@'
    f'{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}'
)

engine = create_async_engine(PG_DSN)
AsyncSession = async_sessionmaker(engine, expire_on_commit=False)

 
class Base(DeclarativeBase, AsyncAttrs):
    
    @property
    def id_json(self):
        return {'id': self.id}
    

class Advertisement(Base):
    __tablename__ = 'advertisements'

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True)
    title: MappedColumn[str] = mapped_column(String)
    description: MappedColumn[str] = mapped_column(String)
    date_create: MappedColumn[datetime.datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )
    author: MappedColumn[str] = mapped_column(String)


    @property
    def convert_json(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'date_create': int(self.date_create.timestamp()),
            'author': self.author,
        }
    

async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_orm():
    await engine.dispose()
