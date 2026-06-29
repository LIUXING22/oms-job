"""字段映射配置模型"""

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, TimestampMixin, gen_uuid


class SyncFieldMapping(Base, TimestampMixin):
    __tablename__ = "oms_sync_field_mappings"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    task_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="order / product / inventory"
    )
    source_field: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="电商字段名"
    )
    target_field: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="U8字段名"
    )
    transform_rule: Mapped[str | None] = mapped_column(
        String(200), comment="转换规则（表达式/函数名）"
    )
    default_value: Mapped[str | None] = mapped_column(String(200), comment="默认值")
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    def __repr__(self) -> str:
        return (
            f"<SyncFieldMapping({self.task_type}: "
            f"{self.source_field} -> {self.target_field})>"
        )
