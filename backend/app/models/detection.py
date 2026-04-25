from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class DetectionHistory(Base):
    __tablename__ = "detection_history"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(50), nullable=False, index=True)
    owner_id = Column(Integer, ForeignKey("owners.id"), nullable=True)
    owner_name = Column(String(255), nullable=True)
    face_thumbnail_path = Column(String(512), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    confidence = Column(Float, nullable=True)

    owner = relationship("Owner", back_populates="detections")