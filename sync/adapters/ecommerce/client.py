"""电商平台 HTTP 客户端"""

from typing import Any

from httpx import AsyncClient

from config import get_settings
from sync.adapters.ecommerce.base import BaseEcommerceAdapter

settings = get_settings()


class EcommerceClient(BaseEcommerceAdapter):
    """电商平台 API 客户端"""

    def __init__(self):
        self.client = AsyncClient(
            base_url=settings.ecommerce_api_base_url,
            timeout=settings.ecommerce_timeout,
            headers={"Authorization": f"Bearer {settings.ecommerce_api_key}"},
        )

    async def get_orders(self, modified_after: str | None = None, page: int = 1, page_size: int = 100) -> list[dict[str, Any]]:
        # TODO: 对接真实电商 API
        return []

    async def get_products(self, modified_after: str | None = None, page: int = 1, page_size: int = 100) -> list[dict[str, Any]]:
        return []

    async def get_inventory(self, sku_codes: list[str]) -> list[dict[str, Any]]:
        return []

    async def close(self):
        await self.client.aclose()
