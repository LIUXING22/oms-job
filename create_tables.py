"""一次性建表脚本：在 jeecg-boot 数据库中创建 oms_ 前缀的所有表"""

import asyncio

from sqlalchemy import inspect

from config import get_settings
from dependencies import engine
from models.base import Base

# 确保导入所有模型（触发 __tablename__ 注册）
import models  # noqa: F401


async def create_tables() -> None:
    """创建所有 oms_ 前缀的表"""
    settings = get_settings()
    print(f"连接数据库: {settings.database_url}")

    async with engine.begin() as conn:
        # 只创建 oms_ 开头的表，不影响 jeecg-boot 原有表
        await conn.run_sync(Base.metadata.create_all)
        print("表结构创建完成！")

    # 列出所有创建的表
    async with engine.connect() as conn:
        table_names = await conn.run_sync(
            lambda sync_conn: inspect(sync_conn).get_table_names()
        )
        oms_tables = [t for t in table_names if t.startswith("oms_")]
        print(f"\n已创建的 oms_ 前缀表 ({len(oms_tables)} 张):")
        for t in oms_tables:
            print(f"  - {t}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(create_tables())
