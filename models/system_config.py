"""系统配置模型"""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, TimestampMixin, gen_uuid


class SystemConfig(Base, TimestampMixin):
    __tablename__ = "oms_system_config"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    config_key: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    config_value: Mapped[str] = mapped_column(Text, nullable=False)
    config_type: Mapped[str] = mapped_column(
        String(20), default="string", comment="string / int / json / bool"
    )
    description: Mapped[str | None] = mapped_column(Text)

    def __repr__(self) -> str:
        return f"<SystemConfig(key={self.config_key})>"
