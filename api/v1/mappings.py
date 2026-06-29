"""字段映射 API"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from services.mapping_service import MappingService

router = APIRouter()


@router.get("/mappings")
async def list_mappings(
    task_type: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """查询字段映射列表"""
    service = MappingService(db)
    return await service.list_mappings(task_type)


@router.post("/mappings")
async def create_mapping(
    task_type: str,
    source_field: str,
    target_field: str,
    transform_rule: str | None = None,
    default_value: str | None = None,
    is_required: bool = False,
    sort_order: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """创建字段映射"""
    service = MappingService(db)
    return await service.create_mapping(
        task_type, source_field, target_field,
        transform_rule, default_value, is_required, sort_order
    )


@router.delete("/mappings/{mapping_id}")
async def delete_mapping(mapping_id: str, db: AsyncSession = Depends(get_db)):
    """删除字段映射"""
    service = MappingService(db)
    await service.delete_mapping(mapping_id)
    return {"ok": True}
