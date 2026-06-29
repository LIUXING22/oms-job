"""日志数据仓库"""

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.task_log import SyncTaskLog
from models.sync_error import SyncError


class TaskLogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, log_id: str) -> SyncTaskLog | None:
        result = await self.session.execute(
            select(SyncTaskLog)
            .where(SyncTaskLog.id == log_id)
            .options(selectinload(SyncTaskLog.errors))
        )
        return result.scalar_one_or_none()

    async def create_log(
        self,
        task_id: str,
        status: str = "running",
        trigger_type: str = "cron",
    ) -> SyncTaskLog:
        log = SyncTaskLog(
            task_id=task_id,
            status=status,
            trigger_type=trigger_type,
            started_at=datetime.now(timezone.utc),
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def finish_log(
        self,
        log_id: str,
        status: str,
        total: int = 0,
        success: int = 0,
        failed: int = 0,
        skipped: int = 0,
        error_message: str | None = None,
        error_traceback: str | None = None,
    ) -> None:
        values = {
            "status": status,
            "finished_at": datetime.now(timezone.utc),
            "total_count": total,
            "success_count": success,
            "failed_count": failed,
            "skipped_count": skipped,
        }
        if error_message:
            values["error_message"] = error_message
        if error_traceback:
            values["error_traceback"] = error_traceback

        from sqlalchemy import update

        await self.session.execute(
            update(SyncTaskLog)
            .where(SyncTaskLog.id == log_id)
            .values(**values)
        )
        await self.session.flush()

    async def add_error(
        self,
        log_id: str,
        source_id: str | None,
        error_type: str,
        error_message: str,
        raw_data: dict | None = None,
    ) -> None:
        error = SyncError(
            task_log_id=log_id,
            source_id=source_id,
            error_type=error_type,
            error_message=error_message,
            raw_data=raw_data or {},
        )
        self.session.add(error)
        await self.session.flush()

    async def list_logs(
        self, task_id: str | None, status: str | None, page: int, page_size: int
    ):
        query = select(SyncTaskLog)
        count_query = select(func.count(SyncTaskLog.id))

        if task_id:
            query = query.where(SyncTaskLog.task_id == task_id)
            count_query = count_query.where(SyncTaskLog.task_id == task_id)
        if status:
            query = query.where(SyncTaskLog.status == status)
            count_query = count_query.where(SyncTaskLog.status == status)

        query = query.order_by(SyncTaskLog.started_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size)

        result = await self.session.execute(query)
        total_result = await self.session.execute(count_query)

        return list(result.scalars().all()), total_result.scalar()

    async def get_dashboard_stats(self) -> dict:
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        total = await self.session.execute(
            select(func.count(SyncTaskLog.id))
            .where(SyncTaskLog.started_at >= today)
        )
        success = await self.session.execute(
            select(func.count(SyncTaskLog.id))
            .where(SyncTaskLog.status == "success")
            .where(SyncTaskLog.started_at >= today)
        )
        failed = await self.session.execute(
            select(func.count(SyncTaskLog.id))
            .where(SyncTaskLog.status == "failed")
            .where(SyncTaskLog.started_at >= today)
        )

        return {
            "today_total": total.scalar() or 0,
            "today_success": success.scalar() or 0,
            "today_failed": failed.scalar() or 0,
        }
