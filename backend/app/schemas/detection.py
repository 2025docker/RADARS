from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DetectionHistoryBase(BaseModel):
    plate_number: str
    owner_id: Optional[int] = None
    owner_name: Optional[str] = None
    face_thumbnail_path: Optional[str] = None
    confidence: Optional[float] = None


class DetectionHistoryCreate(DetectionHistoryBase):
    pass


class DetectionHistoryResponse(DetectionHistoryBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class PaginationParams:
    def __init__(self, page: int = 1, limit: int = 20):
        self.page = max(1, page)
        self.limit = min(100, max(1, limit))
        self.offset = (self.page - 1) * self.limit