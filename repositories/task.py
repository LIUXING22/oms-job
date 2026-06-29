"""任务数据仓库"""

from datetime import datetime, timezone

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.task import SyncTask


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[SyncTask]:
        result = await self.session.execute(select(SyncTask))
        return list(result.scalars().all())

    async def get_enabled(self) -> list[SyncTask]:
        result = await self.session.execute(
            select(SyncTask).where(SyncTask.is_enabled == True)
        )
        return list(result.scalars().all())

    async def get_by_id(self, task_id: str) -> SyncTask | None:
        result = await self.session.execute(
            select(SyncTask).where(SyncTask.id == task_id)
        )
        return result.scalar_one_or_none()

    async def create(self, task: SyncTask) -> SyncTask:
        self.session.add(task)
        await self.session.flush()
        return task

    async def update(self, task_id: str, **kwargs) -> SyncTask | None:
        kwargs["updated_at"] = datetime.now(timezone.utc)
        await self.session.execute(
            update(SyncTask).where(SyncTask.id == task_id).values(**kwargs)
        )
        await self.session.flush()
        return await self.get_by_id(task_id)

    async def delete(self, task_id: str) -> bool:
        result = await self.session.execute(
            delete(SyncTask).where(SyncTask.id == task_id)
        )
        await self.session.flush()
        return result.rowcount > 0
