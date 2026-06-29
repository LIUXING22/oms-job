"""同步编排器：协调 fetch → transform → push 流程"""

import traceback
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from models.task import SyncTask
from models.task_log import SyncTaskLog
from sync.base import BaseSyncStrategy
from sync.strategies.order_sync import OrderSyncStrategy
from utils.logger import logger

STRATEGY_MAP: dict[str, type[BaseSyncStrategy]] = {
    "order_sync": OrderSyncStrategy,
    "product_sync": OrderSyncStrategy,    # TODO: 实现 ProductSyncStrategy
    "inventory_sync": OrderSyncStrategy,  # TODO: 实现 InventorySyncStrategy
}


class SyncOrchestrator:
    """同步编排器"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, task: SyncTask, trigger_type: str = "cron") -> SyncTaskLog:
        """执行一次同步任务"""
        from repositories.task_log import TaskLogRepository

        log_repo = TaskLogRepository(self.session)
        log = await log_repo.create_log(
            task_id=task.id,
            status="running",
            trigger_type=trigger_type,
        )

        strategy_cls = STRATEGY_MAP.get(task.task_type)
        if not strategy_cls:
            await log_repo.finish_log(
                log.id, "failed", error_message=f"未知任务类型: {task.task_type}"
            )
            return log

        strategy = strategy_cls(self.session)
        total = success = failed = skipped = 0

        try:
            logger.info(f"开始拉取数据: task={task.name}")
            data = await strategy.fetch(task)
            total = len(data)

            if data:
                logger.info(f"开始转换数据: task={task.name}, count={total}")
                transformed = await strategy.transform(task, data)

                logger.info(f"开始推送数据: task={task.name}, count={total}")
                success, failed, skipped = await strategy.push(task, transformed)

            await log_repo.finish_log(
                log.id,
                status="success" if failed == 0 else ("partial" if success > 0 else "failed"),
                total=total,
                success=success,
                failed=failed,
                skipped=skipped,
            )
            logger.info(
                f"同步完成: task={task.name}, total={total}, "
                f"success={success}, failed={failed}, skipped={skipped}"
            )

        except Exception as e:
            logger.error(f"同步失败: task={task.name}, error={e}")
            await log_repo.finish_log(
                log.id,
                status="failed",
                total=total,
                success=success,
                failed=failed,
                skipped=skipped,
                error_message=str(e),
                error_traceback=traceback.format_exc(),
            )

        return log
