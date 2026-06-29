"""应用配置管理，基于 pydantic-settings 加载环境变量"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ---- 应用 ----
    app_name: str = "OMS同步系统"
    app_version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"

    # ---- 数据库 ----
    database_url: str = "postgresql+asyncpg://postgres:feasycom@192.168.100.12:5432/jeecg-boot"

    # ---- 电商平台 ----
    ecommerce_api_base_url: str = "https://api.example-ecommerce.com"
    ecommerce_api_key: str = ""
    ecommerce_api_secret: str = ""
    ecommerce_timeout: int = 30

    # ---- U8 ERP ----
    u8_api_base_url: str = "http://u8-server/api"
    u8_api_key: str = ""
    u8_timeout: int = 60

    # ---- 调度器 ----
    scheduler_max_workers: int = 5
    scheduler_misfire_grace_time: int = 300


@lru_cache
def get_settings() -> Settings:
    return Settings()
