"""分布式锁工具（基于 PostgreSQL advisory lock）"""

from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from utils.logger import logger


@asynccontextmanager
async def pg_advisory_lock(session: AsyncSession, lock_id: int):
    """PG advisory lock 上下文管理器"""
    acquired = await session.execute(
        text("SELECT pg_try_advisory_lock(:lock_id)"),
        {"lock_id": lock_id},
    )
    if not acquired.scalar():
        yield False
        return

    try:
        yield True
    finally:
        await session.execute(
            text("SELECT pg_advisory_unlock(:lock_id)"),
            {"lock_id": lock_id},
        )
        logger.debug(f"释放分布式锁: {lock_id}")
