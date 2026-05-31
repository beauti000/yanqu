from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import os

from app.config import get_settings
from app.core.database import engine, Base
from app.api import projects, documents, testcases, export, ai_models
from app.api.frontend import setup_frontend_routes

# 导入所有模型以确保SQLAlchemy正确解析关系
from app.models import Project, Document, TestCase, AIModelConfig

# 创建数据库表
Base.metadata.create_all(bind=engine)

settings = get_settings()

# 创建上传目录
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="基于LLM的游戏策划案测试用例智能生成系统",
    docs_url="/docs",
    redoc_url="/redoc",
    max_upload_size=None
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册（必须在前端路由之前，以便API路由优先匹配）
app.include_router(projects.router, prefix="/api/projects", tags=["项目管理"])
app.include_router(documents.router, prefix="/api/documents", tags=["文档管理"])
app.include_router(testcases.router, prefix="/api/testcases", tags=["测试用例管理"])
app.include_router(export.router, prefix="/api/export", tags=["导出服务"])
app.include_router(ai_models.router, prefix="/api/ai-models", tags=["AI模型配置"])

# API信息路由（必须在setup_frontend_routes之前）
@app.get("/api/info")
async def api_info():
    """API信息"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }

# 健康检查路由（必须在setup_frontend_routes之前）
@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

# 设置前端路由（在所有API路由之后）
setup_frontend_routes(app)


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} 启动成功")
    logger.info(f"数据库: {settings.DATABASE_URL}")
    
    # 报告当前使用的AI模型配置
    from app.services.model_config_manager import ModelConfigManager
    active_model = ModelConfigManager.get_active_model()
    
    logger.info("=" * 60)
    logger.info("AI模型配置信息:")
    logger.info(f"  模型名称: {active_model['name']}")
    logger.info(f"  模型版本: {active_model.get('model_version', 'N/A')}")
    logger.info(f"  模型类型: {active_model['model_type']}")
    logger.info(f"  API地址: {active_model['api_url']}")
    logger.info(f"  配置来源: {active_model['source']}")
    logger.info(
        f"  价格配置: "
        f"输入¥{active_model['input_price']}/M tokens, "
        f"输出¥{active_model['output_price']}/M tokens"
    )
    logger.info("=" * 60)
    
    # 初始化示例AI模型配置
    from app.core.database import SessionLocal
    from app.models.ai_model import AIModelConfig
    
    db = SessionLocal()
    try:
        # 检查是否已有配置
        existing_count = db.query(AIModelConfig).count()
        if existing_count == 0:
            logger.info("初始化示例AI模型配置...")
            sample_configs = [
                AIModelConfig(
                    name="qwen-turbo",
                    model_type="Qwen",
                    api_key="sk-example-qwen-turbo-key-12345",
                    api_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                    model_version="qwen-turbo",
                    input_price=2.0,
                    output_price=6.0,
                    is_enabled=True
                ),
                AIModelConfig(
                    name="DeepSeek-V3",
                    model_type="DeepSeek",
                    api_key="sk-example-deepseek-key-67890",
                    api_url="https://api.deepseek.com/v1",
                    model_version="deepseek-chat",
                    input_price=1.0,
                    output_price=2.0,
                    is_enabled=False
                ),
                AIModelConfig(
                    name="通义千问-Max",
                    model_type="通义千问",
                    api_key="sk-example-tongyi-max-key-11111",
                    api_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                    model_version="qwen-max",
                    input_price=20.0,
                    output_price=60.0,
                    is_enabled=False
                ),
                AIModelConfig(
                    name="LongCat-Flash",
                    model_type="LongCat",
                    api_key="sk-example-longcat-key-22222",
                    api_url="https://api.longcat.com/v1",
                    model_version="LongCat-Flash-Chat",
                    input_price=0.0,
                    output_price=0.0,
                    is_enabled=False
                )
            ]
            db.add_all(sample_configs)
            db.commit()
            logger.info(f"已初始化 {len(sample_configs)} 个示例AI模型配置")
    except Exception as e:
        logger.error(f"初始化示例AI模型配置失败: {e}")
        db.rollback()
    finally:
        db.close()


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("应用关闭")
