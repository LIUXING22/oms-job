"""APScheduler 调度引擎

基于 APScheduler 3.x AsyncIOScheduler，集成 FastAPI lifespan。
任务配置持久化在 PostgreSQL 中，启动时自动加载。
"""

import hashlib
from datetime import datetime, timezone

from apscheduler.executors.asyncio import AsyncIOExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from models.task import SyncTask
from repositories.task import TaskRepository
from sync.orchestrator import SyncOrchestrator
from utils.lock import pg_advisory_lock
from utils.logger import logger

settings = get_settings()


# ── 全局调度器实例 ──────────────────────────────────────────
scheduler = AsyncIOScheduler(
    executors={"default": AsyncIOExecutor()},
    job_defaults={
        "coalesce": True,
        "max_instances": 1,
        "misfire_grace_time": settings.scheduler_misfire_grace_time,
    },
)


async def init_scheduler(db_url: str) -> None:
    """初始化调度器，配置 PG 持久化存储并启动"""
    sync_url = db_url.replace("+asyncpg", "+psycopg2").replace(
        "postgresql+asyncpg://", "postgresql+psycopg2://"
    )
    scheduler.add_jobstore(
        SQLAlchemyJobStore(url=sync_url, tablename="oms_apscheduler_jobs"),
        alias="default",
    )
    scheduler.start()
    logger.info("APScheduler 调度器已启动")


async def load_tasks_from_db(session: AsyncSession) -> None:
    """从数据库加载所有启用的任务并注册到调度器"""
    repo = TaskRepository(session)
    tasks = await repo.get_enabled()
    for task in tasks:
        await add_job_for_task(task)
    logger.info(f"已从数据库加载 {len(tasks)} 个同步任务")


async def add_job_for_task(task: SyncTask) -> None:
    """为单个任务注册调度 job"""
    job_id = f"sync_task_{task.id}"
    lock_id = _task_lock_id(task.id)

    async def job_wrapper() -> None:
        """Job 包装器：创建独立 session + 获取分布式锁"""
        from dependencies import async_session_factory

        async with async_session_factory() as session:
            async with pg_advisory_lock(session, lock_id) as acquired:
                if not acquired:
                    logger.info(f"任务 {task.name} 正在其他实例执行，跳过")
                    return
                logger.info(f"开始执行同步任务: {task.name}")
                orchestrator = SyncOrchestrator(session)
                await orchestrator.execute(task, trigger_type="cron")

    scheduler.add_job(
        job_wrapper,
        trigger="cron",
        id=job_id,
        name=task.name,
        replace_existing=True,
        **parse_cron(task.cron_expression),
    )
    logger.info(f"注册调度任务: {task.name} (cron={task.cron_expression})")


def remove_job_for_task(task_id: str) -> None:
    """移除任务的调度 job"""
    job_id = f"sync_task_{task_id}"
    try:
        scheduler.remove_job(job_id)
        logger.info(f"移除调度任务: {job_id}")
    except Exception:
        pass


def _task_lock_id(task_id: str) -> int:
    """根据 task_id 生成 PG advisory lock 的整数 ID"""
    return int(hashlib.md5(task_id.encode()).hexdigest()[:8], 16) % (2**31 - 1)


def parse_cron(expression: str) -> dict:
    """解析 cron 表达式为标准格式

    支持两种格式：
    1. 标准5位: "*/5 * * * *"
    2. 带秒的6位: "*/30 * * * * *"
    """
    parts = expression.strip().split()
    if len(parts) == 5:
        return {
            "minute": parts[0],
            "hour": parts[1],
            "day": parts[2],
            "month": parts[3],
            "day_of_week": parts[4],
        }
    elif len(parts) == 6:
        return {
            "second": parts[0],
            "minute": parts[1],
            "hour": parts[2],
            "day": parts[3],
            "month": parts[4],
            "day_of_week": parts[5],
        }
    raise ValueError(f"无效的 cron 表达式: {expression}")
