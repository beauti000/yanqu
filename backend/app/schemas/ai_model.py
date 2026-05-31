from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class AIModelConfigBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    model_type: str = Field(..., min_length=1, max_length=50)
    api_key: str = Field(..., min_length=1, max_length=200)
    api_url: str = Field(..., min_length=1, max_length=500)
    model_version: Optional[str] = Field(None, max_length=50)
    input_price: float = Field(0.0, ge=0)
    output_price: float = Field(0.0, ge=0)
    is_enabled: bool = False

    @validator('api_url')
    def validate_api_url(cls, v):
        if not v.startswith(('http://', 'https://')):
            raise ValueError('API URL必须以http://或https://开头')
        return v


class AIModelConfigCreate(AIModelConfigBase):
    pass


class AIModelConfigUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    model_type: Optional[str] = Field(None, min_length=1, max_length=50)
    api_key: Optional[str] = Field(None, min_length=1, max_length=200)
    api_url: Optional[str] = Field(None, min_length=1, max_length=500)
    model_version: Optional[str] = Field(None, max_length=50)
    input_price: Optional[float] = Field(None, ge=0)
    output_price: Optional[float] = Field(None, ge=0)
    is_enabled: Optional[bool] = None

    @validator('api_url')
    def validate_api_url(cls, v):
        if v is not None and not v.startswith(('http://', 'https://')):
            raise ValueError('API URL必须以http://或https://开头')
        return v


class AIModelConfigResponse(BaseModel):
    id: int
    name: str
    model_type: str
    api_key: str  # 脱敏后的API密钥
    api_url: str
    model_version: Optional[str]
    input_price: float
    output_price: float
    is_enabled: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


def mask_api_key(api_key: str) -> str:
    """脱敏API密钥"""
    if len(api_key) <= 8:
        return '****'
    return api_key[:4] + '****' + api_key[-4:]
