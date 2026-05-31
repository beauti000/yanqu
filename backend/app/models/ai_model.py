from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import validates
from app.core.database import Base
from loguru import logger


class AIModelConfig(Base):
    """AI模型配置模型
    
    注意：系统采用单一模型模式，同时只能有一个模型处于启用状态。
    启用新模型时，应在API层自动禁用其他所有模型。
    """
    __tablename__ = "ai_model_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    model_type = Column(String(50), nullable=False, index=True)
    api_key = Column(String(200), nullable=False)
    api_url = Column(String(500), nullable=False)
    model_version = Column(String(50), nullable=True)
    input_price = Column(Float, nullable=False, default=0.0)
    output_price = Column(Float, nullable=False, default=0.0)
    is_enabled = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    @validates('is_enabled')
    def validate_enabled_state(self, key, value):
        """
        验证启用状态
        注意：实际唯一性约束在API层实现，这里只做日志记录
        """
        if value:
            logger.debug(f"模型设置为启用状态，请确保禁用其他模型")
        return value
