"""日志与监控 API"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from repositories.task_log import TaskLogRepository

router = APIRouter()


@router.get("/logs")
async def list_logs(
    task_id: str | None = Query(None, description="按任务ID筛选"),
    status: str | None = Query(None, description="running/success/failed/partial"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """查询任务执行日志列表"""
    repo = TaskLogRepository(db)
    items, total = await repo.list_logs(task_id, status, page, page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/logs/{log_id}")
async def get_log_detail(log_id: str, db: AsyncSession = Depends(get_db)):
    """获取日志详情（含错误列表）"""
    repo = TaskLogRepository(db)
    log = await repo.get_by_id(log_id)
    return log


@router.get("/dashboard")
async def dashboard(db: AsyncSession = Depends(get_db)):
    """同步仪表板统计"""
    repo = TaskLogRepository(db)
    return await repo.get_dashboard_stats()
