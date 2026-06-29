"""任务管理 API"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from services.task_service import TaskService

router = APIRouter()


@router.get("/tasks")
async def list_tasks(db: AsyncSession = Depends(get_db)):
    """获取所有同步任务"""
    service = TaskService(db)
    return await service.list_tasks()


@router.post("/tasks")
async def create_task(
    name: str,
    task_type: str,
    cron_expression: str,
    direction: str = "单向",
    batch_size: int = 100,
    timeout_seconds: int = 600,
    retry_max: int = 3,
    retry_delay: int = 60,
    description: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """创建同步任务"""
    service = TaskService(db)
    return await service.create_task(
        name, task_type, cron_expression, direction,
        batch_size, timeout_seconds, retry_max, retry_delay, description
    )


@router.put("/tasks/{task_id}")
async def update_task(
    task_id: str,
    name: str | None = None,
    cron_expression: str | None = None,
    is_enabled: bool | None = None,
    db: AsyncSession = Depends(get_db),
):
    """更新同步任务"""
    service = TaskService(db)
    return await service.update_task(task_id, name, cron_expression, is_enabled)


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str, db: AsyncSession = Depends(get_db)):
    """删除同步任务"""
    service = TaskService(db)
    await service.delete_task(task_id)
    return {"ok": True}


@router.post("/tasks/{task_id}/run")
async def run_task_now(task_id: str, db: AsyncSession = Depends(get_db)):
    """手动触发任务执行"""
    service = TaskService(db)
    return await service.run_task_now(task_id)
