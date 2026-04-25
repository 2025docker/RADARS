from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OwnerBase(BaseModel):
    name: str


class OwnerCreate(OwnerBase):
    face_image: Optional[str] = None


class OwnerResponse(OwnerBase):
    id: int
    face_image_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class OwnerWithVehicles(OwnerResponse):
    vehicles: list = []

    class Config:
        from_attributes = True