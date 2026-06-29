"""任务执行日志模型"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base, TimestampMixin, gen_uuid

if TYPE_CHECKING:
    from models.task import SyncTask
    from models.sync_error import SyncError


class SyncTaskLog(Base, TimestampMixin):
    __tablename__ = "oms_sync_task_logs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    task_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("oms_sync_tasks.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="running",
        comment="running / success / failed / partial"
    )
    trigger_type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="cron",
        comment="cron / manual"
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    total_count: Mapped[int] = mapped_column(Integer, default=0, comment="总处理数")
    success_count: Mapped[int] = mapped_column(Integer, default=0, comment="成功数")
    failed_count: Mapped[int] = mapped_column(Integer, default=0, comment="失败数")
    skipped_count: Mapped[int] = mapped_column(Integer, default=0, comment="跳过数")
    error_message: Mapped[str | None] = mapped_column(Text)
    error_traceback: Mapped[str | None] = mapped_column(Text)

    task: Mapped["SyncTask"] = relationship("SyncTask", back_populates="logs")
    errors: Mapped[list["SyncError"]] = relationship(
        "SyncError", back_populates="task_log", lazy="selectin"
    )

    def __repr__(self) -> str:
        return (
            f"<SyncTaskLog(id={self.id}, task_id={self.task_id}, "
            f"status={self.status})>"
        )
