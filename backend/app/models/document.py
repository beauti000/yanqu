from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class DocumentStatus(str, enum.Enum):
    """文档处理状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(Base):
    """文档模型"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_type = Column(String(50), nullable=False)  # docx, pdf, md, txt
    file_size = Column(Integer, nullable=False)
    
    status = Column(
        Enum(DocumentStatus),
        default=DocumentStatus.PENDING,
        nullable=False
    )
    
    parsed_content = Column(Text, nullable=True)  # 解析后的内容
    analysis_result = Column(Text, nullable=True)  # LLM分析结果 (JSON)
    images = Column(Text, nullable=True)  # 图片元数据 (JSON格式)
    
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    project = relationship("Project", back_populates="documents")
    testcases = relationship("TestCase", back_populates="document", cascade="all, delete-orphan")
