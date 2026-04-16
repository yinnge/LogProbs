"""
应用配置
"""
import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""

    # 应用基础配置
    APP_NAME: str = "LLM Model Fingerprint Management System"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    DEBUG: bool = True

    # 服务器配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # 数据库配置
    DATABASE_URL: str = "postgresql://fingerprint_user:fingerprint_pass@postgres:5432/fingerprint_db"

    # 安全配置
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost", "http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """解析 CORS_ORIGINS，支持逗号分隔的字符串或 JSON 数组"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # 时区
    TZ: str = "Asia/Shanghai"

    # 日志配置
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
