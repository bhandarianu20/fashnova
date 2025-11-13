from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class ImageUploadResponse(BaseModel):
    image_id: str
    original_url: str
    thumbnail_urls: Dict[str, str]
    analysis: Dict
    message: str


class FashionQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    designer_id: str = Field(default="demo-designer")


class FashionQueryResponse(BaseModel):
    answer: str
    images: List[Dict]
    tokens_used: Optional[int] = 0
    query_type: str


class ImageMetadata(BaseModel):
    image_id: str
    original_url: str
    thumbnail_urls: Dict[str, str]
    description: str
    tags: List[str]
    colors: List[str]
    designer_id: str
    upload_date: str


class HealthResponse(BaseModel):
    status: str
    version: str
    services: Dict[str, str]


class BulkImageUploadResult(BaseModel):
    filename: str
    image_id: Optional[str] = None
    status: str  # "success", "failed", "processing"
    message: Optional[str] = None
    thumbnail_url: Optional[str] = None


class BulkUploadResponse(BaseModel):
    total: int
    successful: int
    failed: int
    results: List[BulkImageUploadResult]
    message: str
