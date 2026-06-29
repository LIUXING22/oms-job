"""字段转换器基类"""

from abc import ABC, abstractmethod
from typing import Any

from models.field_mapping import SyncFieldMapping
from repositories.mapping import MappingRepository


class BaseTransformer(ABC):
    """字段转换器抽象基类"""

    def __init__(self, session):
        self.session = session
        self.mapping_repo = MappingRepository(session)

    async def get_mappings(self, task_type: str) -> list[SyncFieldMapping]:
        return await self.mapping_repo.get_by_task_type(task_type)

    @abstractmethod
    async def transform(self, task_type: str, source_data: dict[str, Any]) -> dict[str, Any]:
        ...
