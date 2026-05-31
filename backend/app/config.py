from pydantic_settings import BaseSettings
from typing import List, Union
from functools import lru_cache
from pydantic import field_validator


class Settings(BaseSettings):
    """应用配置管理"""
    
    # LLM Configuration (智谱AI - 默认)
    LLM_MODEL_ID: str = "GLM-4.5-Air"
    LLM_API_KEY: str
    LLM_BASE_URL: str = "https://open.bigmodel.cn/api/paas/v4/"
    
    # OpenAI Configuration (备用)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./testcase_generator.db"
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Application Settings
    APP_NAME: str = "游戏策划案测试用例生成系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # File Upload Settings
    MAX_FILE_SIZE: int = 10485760  # 10MB - 已移除文件大小限制
    UPLOAD_DIR: str = "./uploads"
    SUPPORTED_FORMATS: Union[List[str], str] = ["docx", "pdf", "md", "txt", "xlsx", "xls"]
    
    # Celery Configuration
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    @field_validator('SUPPORTED_FORMATS', mode='before')
    @classmethod
    def parse_formats(cls, v):
        """解析支持的文件格式配置"""
        if isinstance(v, str):
            # 支持逗号分隔的字符串格式
            return [fmt.strip() for fmt in v.split(',') if fmt.strip()]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
