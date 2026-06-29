"""电商订单缓存模型（用于增量同步）"""

from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, TimestampMixin, gen_uuid


class EcomOrder(Base, TimestampMixin):
    __tablename__ = "oms_ecom_orders"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    platform_order_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, comment="平台订单号"
    )
    sync_status: Mapped[str] = mapped_column(
        String(20), default="pending", comment="pending / synced / failed"
    )
    raw_data: Mapped[dict] = mapped_column(JSONB, nullable=False, comment="原始数据")
    u8_order_id: Mapped[str | None] = mapped_column(
        String(100), comment="同步后U8订单号"
    )
    last_sync_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_msg: Mapped[str | None] = mapped_column(Text)

    def __repr__(self) -> str:
        return (
            f"<EcomOrder(platform_id={self.platform_order_id}, "
            f"status={self.sync_status})>"
        )
