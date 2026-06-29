"""电商平台适配器基类"""

from abc import ABC, abstractmethod
from typing import Any


class BaseEcommerceAdapter(ABC):
    """电商平台适配器抽象基类"""

    @abstractmethod
    async def get_orders(self, modified_after: str | None = None, page: int = 1, page_size: int = 100) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    async def get_products(self, modified_after: str | None = None, page: int = 1, page_size: int = 100) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    async def get_inventory(self, sku_codes: list[str]) -> list[dict[str, Any]]:
        ...
