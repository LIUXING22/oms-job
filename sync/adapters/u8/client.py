"""U8 ERP HTTP 客户端"""

from typing import Any

from httpx import AsyncClient

from config import get_settings
from sync.adapters.u8.base import BaseU8Adapter

settings = get_settings()


class U8Client(BaseU8Adapter):
    """U8 ERP API 客户端"""

    def __init__(self):
        self.client = AsyncClient(
            base_url=settings.u8_api_base_url,
            timeout=settings.u8_timeout,
            headers={"Authorization": f"Bearer {settings.u8_api_key}"},
        )

    async def create_order(self, data: dict[str, Any]) -> Any:
        # TODO: 对接 U8 ERP API
        return {"success": True}

    async def query_order(self, order_code: str) -> dict[str, Any] | None:
        # TODO: 对接 U8 ERP API
        return None

    async def close(self):
        await self.client.aclose()
