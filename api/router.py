"""API 路由聚合"""

from fastapi import APIRouter

from api.v1.tasks import router as tasks_router
from api.v1.logs import router as logs_router
from api.v1.mappings import router as mappings_router

router = APIRouter(prefix="/api/v1")

router.include_router(tasks_router, tags=["任务管理"])
router.include_router(logs_router, tags=["日志与监控"])
router.include_router(mappings_router, tags=["字段映射"])
