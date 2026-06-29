"""同步策略基类"""

from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from models.task import SyncTask
from repositories.task_log import TaskLogRepository


class BaseSyncStrategy(ABC):
    """同步策略抽象基类"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.log_repo = TaskLogRepository(session)

    @abstractmethod
    async def fetch(self, task: SyncTask) -> list[dict[str, Any]]:
        """从电商平台拉取数据"""
        ...

    @abstractmethod
    async def transform(self, task: SyncTask, data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """转换数据为 U8 格式"""
        ...

    @abstractmethod
    async def push(self, task: SyncTask, data: list[dict[str, Any]]) -> tuple[int, int, int]:
        """推送到 U8 ERP，返回 (成功数, 失败数, 跳过数)"""
        ...
