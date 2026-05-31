from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.document import DocumentStatus


class DocumentBase(BaseModel):
    filename: str
    file_type: str


class DocumentUploadResponse(BaseModel):
    id: int
    project_id: int
    filename: str
    file_type: str
    file_size: int
    status: DocumentStatus
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentResponse(DocumentBase):
    id: int
    project_id: int
    file_size: int
    status: DocumentStatus
    parsed_content: Optional[str] = None
    analysis_result: Optional[str] = None
    images: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentStatusResponse(BaseModel):
    id: int
    status: DocumentStatus
    error_message: Optional[str] = None
    updated_at: datetime

    class Config:
        from_attributes = True
