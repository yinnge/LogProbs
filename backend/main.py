"""
FastAPI 主应用
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
import logging

# 配置日志
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="LLM 模型指纹库管理系统 API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 根路径
@app.get("/")
async def root():
    return {
        "message": "LLM Model Fingerprint Management System API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "api": settings.API_PREFIX,
    }


# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


# 导入路由
from app.api import fingerprints
from app.api import pricing

# 注册路由
app.include_router(
    fingerprints.router,
    prefix=f"{settings.API_PREFIX}/fingerprints",
    tags=["Fingerprints"]
)

app.include_router(
    pricing.router,
    prefix=f"{settings.API_PREFIX}/pricing",
    tags=["Pricing"]
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
    )
