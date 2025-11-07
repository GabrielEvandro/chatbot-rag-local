import asyncpg
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

class Database:
    _pool: asyncpg.Pool = None
    
    @classmethod
    async def get_pool(cls) -> asyncpg.Pool:
        if cls._pool is None:
            cls._pool = await asyncpg.create_pool(
                settings.DB_URL,
                min_size=2,
                max_size=10,
                command_timeout=60
            )
            logger.info("Pool de conexão PostgreSQL criado")
        return cls._pool
    
    @classmethod
    async def close(cls):
        if cls._pool:
            await cls._pool.close()
            logger.info("Pool de conexão PostgreSQL fechado")
    
    @classmethod
    async def execute_query(cls, query: str, *args):
        pool = await cls.get_pool()
        async with pool.acquire() as conn:
            return await conn.execute(query, *args)
    
    @classmethod
    async def fetch_query(cls, query: str, *args):
        pool = await cls.get_pool()
        async with pool.acquire() as conn:
            return await conn.fetch(query, *args)
    
    @classmethod
    async def fetch_one(cls, query: str, *args):
        pool = await cls.get_pool()
        async with pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

