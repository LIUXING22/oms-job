"""字段映射业务服务"""

from sqlalchemy.ext.asyncio import AsyncSession

from models.field_mapping import SyncFieldMapping
from repositories.mapping import MappingRepository


class MappingService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = MappingRepository(session)

    async def list_mappings(self, task_type: str | None = None) -> list[SyncFieldMapping]:
        if task_type:
            return await self.repo.get_by_task_type(task_type)
        return await self.repo.get_all()

    async def create_mapping(
        self,
        task_type: str,
        source_field: str,
        target_field: str,
        transform_rule: str | None = None,
        default_value: str | None = None,
        is_required: bool = False,
        sort_order: int = 0,
    ) -> SyncFieldMapping:
        mapping = SyncFieldMapping(
            task_type=task_type,
            source_field=source_field,
            target_field=target_field,
            transform_rule=transform_rule,
            default_value=default_value,
            is_required=is_required,
            sort_order=sort_order,
        )
        return await self.repo.create(mapping)

    async def delete_mapping(self, mapping_id: str) -> bool:
        return await self.repo.delete_by_id(mapping_id)
