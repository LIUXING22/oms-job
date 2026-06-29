"""同步任务定义模型"""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base, TimestampMixin, gen_uuid

if TYPE_CHECKING:
    from models.task_log import SyncTaskLog


class SyncTask(Base, TimestampMixin):
    __tablename__ = "oms_sync_tasks"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="任务名称")
    task_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="order_sync / product_sync / inventory_sync"
    )
    direction: Mapped[str] = mapped_column(
        String(20), nullable=False, default="单向", comment="单向 / 双向"
    )
    cron_expression: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="cron 表达式"
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="是否启用"
    )
    batch_size: Mapped[int] = mapped_column(
        Integer, default=100, comment="每批处理量"
    )
    timeout_seconds: Mapped[int] = mapped_column(
        Integer, default=600, comment="超时时间(秒)"
    )
    retry_max: Mapped[int] = mapped_column(
        Integer, default=3, comment="最大重试次数"
    )
    retry_delay: Mapped[int] = mapped_column(
        Integer, default=60, comment="重试间隔(秒)"
    )
    params: Mapped[dict] = mapped_column(
        JSONB, default=dict, comment="扩展参数"
    )
    description: Mapped[str | None] = mapped_column(Text, comment="描述")

    logs: Mapped[list["SyncTaskLog"]] = relationship(
        "SyncTaskLog", back_populates="task", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<SyncTask(id={self.id}, name={self.name}, type={self.task_type})>"
