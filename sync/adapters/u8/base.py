"""U8 ERP 适配器基类"""

from abc import ABC, abstractmethod
from typing import Any


class BaseU8Adapter(ABC):
    """U8 ERP 适配器抽象基类"""

    @abstractmethod
    async def create_order(self, data: dict[str, Any]) -> Any:
        ...

    @abstractmethod
    async def query_order(self, order_code: str) -> dict[str, Any] | None:
        ...
