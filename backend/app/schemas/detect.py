from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DetectionRequest(BaseModel):
    image: str


class DetectionResponse(BaseModel):
    detected: bool
    plate: Optional[str] = None
    confidence: Optional[float] = None
    registered: bool = False
    owner: Optional[dict] = None


class RegisterRequest(BaseModel):
    plate_number: str
    owner_name: str
    face_image: str