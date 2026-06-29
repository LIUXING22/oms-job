"""同步错误详情模型"""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base, TimestampMixin, gen_uuid

if TYPE_CHECKING:
    from models.task_log import SyncTaskLog


class SyncError(Base, TimestampMixin):
    __tablename__ = "oms_sync_errors"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    task_log_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("oms_sync_task_logs.id"), nullable=False
    )
    source_id: Mapped[str | None] = mapped_column(
        String(100), comment="电商平台数据ID"
    )
    error_type: Mapped[str | None] = mapped_column(
        String(50), comment="api_error / mapping_error / validation_error"
    )
    error_message: Mapped[str | None] = mapped_column(Text)
    raw_data: Mapped[dict | None] = mapped_column(JSONB, comment="原始数据快照")
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)

    task_log: Mapped["SyncTaskLog"] = relationship("SyncTaskLog", back_populates="errors")

    def __repr__(self) -> str:
        return f"<SyncError(id={self.id}, type={self.error_type})>"
