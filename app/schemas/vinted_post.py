from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class VintedPostImageBase(BaseModel):
    filename: str
    file_path: str
    file_size: int
    mime_type: str
    display_order: int = 0


class VintedPostImageCreate(VintedPostImageBase):
    pass


class VintedPostImageResponse(VintedPostImageBase):
    id: int
    uuid: UUID
    vinted_post_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VintedPostBase(BaseModel):
    short_description: str = Field(..., min_length=1, max_length=1000)


class VintedPostCreate(VintedPostBase):
    pass


class VintedPostUpdate(BaseModel):
    short_description: Optional[str] = Field(None, min_length=1, max_length=1000)
    ai_generated_description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(draft|generated|published)$")


class VintedPostResponse(VintedPostBase):
    id: int
    uuid: UUID
    created_by_user_id: int
    ai_generated_description: Optional[str] = None
    ai_provider: Optional[str] = None
    ai_prompt_used: Optional[str] = None
    ai_response_metadata: Optional[dict] = None
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    images: List[VintedPostImageResponse] = []

    class Config:
        from_attributes = True


class VintedPostListResponse(BaseModel):
    id: int
    uuid: UUID
    short_description: str
    ai_generated_description: Optional[str] = None
    status: str
    created_at: datetime
    image_count: int

    class Config:
        from_attributes = True


class VintedPostGenerateRequest(BaseModel):
    vinted_post_id: int
    ai_provider: str = Field(..., pattern="^(openai|anthropic|google)$")
    custom_prompt: Optional[str] = Field(None, max_length=2000)


class VintedPostGenerateResponse(BaseModel):
    success: bool
    message: str
    generated_description: Optional[str] = None
    ai_provider: Optional[str] = None
