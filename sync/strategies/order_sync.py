"""订单同步策略"""

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from models.task import SyncTask
from sync.base import BaseSyncStrategy
from utils.logger import logger


class OrderSyncStrategy(BaseSyncStrategy):
    """订单同步：电商订单 → U8 销售订单"""

    async def fetch(self, task: SyncTask) -> list[dict[str, Any]]:
        """从电商平台拉取待同步订单"""
        logger.info(f"拉取订单: batch_size={task.batch_size}")
        # TODO: 对接真实电商 API
        return []

    async def transform(self, task: SyncTask, data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """将电商订单数据转换为 U8 格式"""
        logger.info(f"转换订单: count={len(data)}")
        # TODO: 实现字段映射转换
        return data

    async def push(self, task: SyncTask, data: list[dict[str, Any]]) -> tuple[int, int, int]:
        """推送订单到 U8 ERP"""
        logger.info(f"推送订单: count={len(data)}")
        # TODO: 对接 U8 ERP API
        success = len(data)
        return success, 0, 0
