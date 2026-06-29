"""订单字段转换器"""

from typing import Any

from sync.transformers.base import BaseTransformer


class OrderTransformer(BaseTransformer):
    """电商订单字段 → U8 销售订单字段"""

    async def transform(self, task_type: str, source_data: dict[str, Any]) -> dict[str, Any]:
        mappings = await self.get_mappings(task_type)
        target_data = {}

        for mapping in mappings:
            value = source_data.get(mapping.source_field)
            if value is None and mapping.default_value:
                value = mapping.default_value
            if mapping.is_required and value is None:
                raise ValueError(f"必填字段缺失: {mapping.source_field}")
            if mapping.transform_rule:
                value = self._apply_rule(mapping.transform_rule, value)
            target_data[mapping.target_field] = value

        return target_data

    def _apply_rule(self, rule: str, value: Any) -> Any:
        """应用简单的转换规则"""
        if rule == "strip":
            return str(value).strip() if value else value
        if rule == "upper":
            return str(value).upper() if value else value
        if rule == "lower":
            return str(value).lower() if value else value
        return value
