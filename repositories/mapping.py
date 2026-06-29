"""映射数据仓库"""

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.field_mapping import SyncFieldMapping


class MappingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[SyncFieldMapping]:
        result = await self.session.execute(
            select(SyncFieldMapping).order_by(SyncFieldMapping.sort_order)
        )
        return list(result.scalars().all())

    async def get_by_task_type(self, task_type: str) -> list[SyncFieldMapping]:
        result = await self.session.execute(
            select(SyncFieldMapping)
            .where(SyncFieldMapping.task_type == task_type)
            .order_by(SyncFieldMapping.sort_order)
        )
        return list(result.scalars().all())

    async def get_by_id(self, mapping_id: str) -> SyncFieldMapping | None:
        result = await self.session.execute(
            select(SyncFieldMapping).where(SyncFieldMapping.id == mapping_id)
        )
        return result.scalar_one_or_none()

    async def create(self, mapping: SyncFieldMapping) -> SyncFieldMapping:
        self.session.add(mapping)
        await self.session.flush()
        return mapping

    async def delete_all_by_type(self, task_type: str) -> None:
        await self.session.execute(
            delete(SyncFieldMapping).where(SyncFieldMapping.task_type == task_type)
        )
        await self.session.flush()

    async def delete_by_id(self, mapping_id: str) -> bool:
        result = await self.session.execute(
            delete(SyncFieldMapping).where(SyncFieldMapping.id == mapping_id)
        )
        await self.session.flush()
        return result.rowcount > 0
