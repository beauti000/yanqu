from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class TestCasePriority(str, enum.Enum):
    """测试用例优先级"""
    P0 = "P0"  # 最高优先级 - 阻塞性
    P1 = "P1"  # 高优先级 - 核心功能
    P2 = "P2"  # 中优先级 - 重要功能
    P3 = "P3"  # 低优先级 - 次要功能


class TestCaseType(str, enum.Enum):
    """测试用例类型 (符合游戏测试标准格式)"""
    FUNCTIONAL = "功能测试"  # 核心功能正常流程验证
    LOGIC = "逻辑测试"  # 业务逻辑、数据计算正确性
    CONFIG = "配置测试"  # 配置变更、热更新验证
    EXCEPTION = "异常测试"  # 错误处理、异常情况
    PERFORMANCE = "性能测试"  # 响应时间、并发性能
    UI = "UI测试"  # 界面显示、交互反馈


class TestCaseStatus(str, enum.Enum):
    """测试用例状态"""
    DRAFT = "draft"  # 草稿
    READY = "ready"  # 就绪
    PASSED = "passed"  # 通过
    FAILED = "failed"  # 失败
    BLOCKED = "blocked"  # 阻塞


class TestCase(Base):
    """测试用例模型"""
    __tablename__ = "testcases"

    id = Column(Integer, primary_key=True, index=True)
    tc_id = Column(String(50), unique=True, index=True)  # 自定义ID: TS-001
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    # 测试用例基本信息
    name = Column(String(500), nullable=False)  # 测试用例名称
    priority = Column(
        String(20),  # 改为字符串类型
        default="P1",
        nullable=False
    )
    test_type = Column(
        String(50),  # 改为字符串类型
        default="功能测试",
        nullable=False
    )
    
    # 测试内容
    precondition = Column(Text, nullable=True)  # 前置条件
    steps = Column(Text, nullable=False)  # 测试步骤 (格式: "1. xxx\n2. xxx")
    expected_result = Column(Text, nullable=False)  # 预期结果
    actual_result = Column(Text, nullable=True)  # 实际结果
    
    # 状态 - 使用字符串类型存储
    status = Column(
        String(20),
        default="draft",
        nullable=False
    )
    
    # 备注
    notes = Column(Text, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    project = relationship("Project", back_populates="testcases")
    document = relationship("Document", back_populates="testcases")
