"""OMS — 电商平台到 U8ERP 定时同步系统

FastAPI 应用入口，管理应用生命周期。
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.router import router as api_router
from config import get_settings
from dependencies import async_session_factory, engine
from scheduler.engine import init_scheduler, load_tasks_from_db, scheduler
from utils.logger import logger

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动/关闭调度器和数据库连接"""
    logger.info(f"🚀 {settings.app_name} v{settings.app_version} 启动中...")

    await init_scheduler(settings.database_url)

    async with async_session_factory() as session:
        await load_tasks_from_db(session)

    logger.info("✅ 应用启动完成")
    yield

    logger.info("🛑 正在关闭应用...")
    if scheduler.running:
        scheduler.shutdown(wait=False)
    await engine.dispose()
    logger.info("✅ 应用已关闭")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

app.include_router(api_router)


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "scheduler_running": scheduler.running if scheduler else False,
    }

