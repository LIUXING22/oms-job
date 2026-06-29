"""任务业务服务"""

from sqlalchemy.ext.asyncio import AsyncSession

from models.task import SyncTask
from repositories.task import TaskRepository
from scheduler.engine import add_job_for_task, remove_job_for_task


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = TaskRepository(session)

    async def list_tasks(self) -> list[SyncTask]:
        return await self.repo.get_all()

    async def get_task(self, task_id: str) -> SyncTask | None:
        return await self.repo.get_by_id(task_id)

    async def create_task(
        self,
        name: str,
        task_type: str,
        cron_expression: str,
        direction: str = "单向",
        batch_size: int = 100,
        timeout_seconds: int = 600,
        retry_max: int = 3,
        retry_delay: int = 60,
        description: str | None = None,
    ) -> SyncTask:
        task = SyncTask(
            name=name,
            task_type=task_type,
            cron_expression=cron_expression,
            direction=direction,
            batch_size=batch_size,
            timeout_seconds=timeout_seconds,
            retry_max=retry_max,
            retry_delay=retry_delay,
            description=description,
        )
        task = await self.repo.create(task)
        await add_job_for_task(task)
        return task

    async def update_task(
        self,
        task_id: str,
        name: str | None = None,
        cron_expression: str | None = None,
        is_enabled: bool | None = None,
    ) -> SyncTask | None:
        kwargs = {}
        if name is not None:
            kwargs["name"] = name
        if cron_expression is not None:
            kwargs["cron_expression"] = cron_expression
        if is_enabled is not None:
            kwargs["is_enabled"] = is_enabled

        task = await self.repo.update(task_id, **kwargs)
        if task:
            remove_job_for_task(task_id)
            if task.is_enabled:
                await add_job_for_task(task)
        return task

    async def delete_task(self, task_id: str) -> bool:
        remove_job_for_task(task_id)
        return await self.repo.delete(task_id)

    async def run_task_now(self, task_id: str) -> dict:
        task = await self.repo.get_by_id(task_id)
        if not task:
            return {"error": "任务不存在"}

        from sync.orchestrator import SyncOrchestrator
        orchestrator = SyncOrchestrator(self.session)
        log = await orchestrator.execute(task, trigger_type="manual")
        return {"log_id": log.id, "status": log.status}
