from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Union
from datetime import datetime
from app.models.testcase import TestCasePriority, TestCaseType, TestCaseStatus


class TestCaseBase(BaseModel):
    tc_id: Optional[str] = Field(None, max_length=50)  # 自定义ID: TS-001
    name: str = Field(..., min_length=1, max_length=500)
    priority: str = "P1"  # 改为字符串类型
    test_type: str = "功能测试"  # 改为字符串类型，兼容旧数据
    precondition: Optional[str] = None
    steps: str  # 格式: "1. xxx\n2. xxx"
    expected_result: str
    notes: Optional[str] = None

    @field_validator('priority', mode='before')
    @classmethod
    def convert_priority(cls, v):
        if hasattr(v, 'value'):
            return v.value
        return str(v) if v else "P1"

    @field_validator('test_type', mode='before')
    @classmethod
    def convert_test_type(cls, v):
        if hasattr(v, 'value'):
            return v.value
        return str(v) if v else "功能测试"


class TestCaseCreate(TestCaseBase):
    document_id: int
    project_id: int


class TestCaseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    priority: Optional[str] = None
    test_type: Optional[str] = None
    precondition: Optional[str] = None
    steps: Optional[str] = None
    expected_result: Optional[str] = None
    actual_result: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class TestCaseResponse(TestCaseBase):
    id: int
    document_id: int
    project_id: int
    actual_result: Optional[str] = None
    status: str = "draft"  # 改为字符串类型
    created_at: datetime
    updated_at: datetime

    @field_validator('status', mode='before')
    @classmethod
    def convert_status(cls, v):
        if hasattr(v, 'value'):
            return v.value
        return str(v) if v else "draft"


class TestCaseListResponse(BaseModel):
    total: int
    testcases: List[TestCaseResponse]
